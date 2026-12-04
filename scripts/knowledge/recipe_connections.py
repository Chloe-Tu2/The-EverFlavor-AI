"""Connect the live recipes to the atlas: World -> zone -> region -> country -> cuisine -> recipe, mapping only.

Rules (foundation brief, med27-coder, 2026-12-03): map existing evidence, never infer a missing country, never
overwrite a conflict, keep provenance. Every link says which evidence made it.

    python scripts/knowledge/recipe_connections.py
    # data/knowledge/recipe_geo_links.parquet, data/knowledge/quality/recipe_connections.json,
    # docs/audits/recipe_connections.md

Evidence, strongest first:
- the country the source gives (`origin_source` labeled) -> its zone and region in `data/reference/world_tree.csv`;
- a cuisine label that names one country (`ORIGIN_LABELS`, or a `country` row of `data/reference/cuisine_labels.csv`)
  on a recipe with no country yet -> that country (method: cuisine label mapping);
- a cuisine label that names an area (`area` rows of `cuisine_labels.csv`) -> an atlas zone, and a region when the
  label names one (method: source label mapping). No country is made from an area.
Countries from a model (`predicted`) are kept but marked needs_review and do not count; countries from a title
word (`named`) are rejected by default (review item 45, med27-coder, 2026-12-03). Labels that disagree (two
countries, two zones, or a label outside the given country's zone) are recorded as a conflict; nothing is chosen.
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
DEMO = ROOT / "data" / "demo"
LABELS = ROOT / "data" / "reference" / "cuisine_labels.csv"
TREE = ROOT / "data" / "reference" / "world_tree.csv"
SOURCES = ROOT / "data" / "reference" / "recipe_sources.csv"
OUT_LINKS = ROOT / "data" / "knowledge" / "recipe_geo_links.parquet"
OUT_JSON = ROOT / "data" / "knowledge" / "quality" / "recipe_connections.json"
OUT_MD = ROOT / "docs" / "audits" / "recipe_connections.md"
BASELINE = ROOT / "data" / "knowledge" / "quality" / "foundation_baseline.json"
COUNTRY_STATUS = {"labeled": "accepted", "predicted": "needs_review", "named": "rejected", "unknown": ""}
COLUMNS = ["recipe_id", "source", "recipe_name", "cuisine_raw", "cuisine_labeled", "origin_country", "origin_source",
           "url", "ingredient_list", "instructions", "servings", "prep_minutes", "cook_minutes", "minutes"]


def label_list(raw: object) -> list[str]:
    """The source's labels, lower case, hyphens as spaces; cuisine_raw's comma-joined labels split."""
    from everflavor.parsing import parse_label_list
    return [part.strip().replace("-", " ") for label in parse_label_list(raw) for part in str(label).split(",")
            if part.strip()]


def load_tables() -> tuple[dict[str, str], dict[str, tuple[str, str]], dict[str, dict[str, str]]]:
    """(label -> country, country -> (zone, region), label -> its area row) from the reviewed tables."""
    from everflavor.cuisine import ORIGIN_LABELS
    table = pd.read_csv(LABELS, dtype=str).fillna("")
    country_of = {label: country for label, (country, _) in ORIGIN_LABELS.items()}
    country_of |= dict(zip(table.loc[table["level"] == "country", "label"],
                           table.loc[table["level"] == "country", "maps_to"], strict=True))
    tree = pd.read_csv(TREE, dtype=str).fillna("")
    place = {row.place: (row.food_zone, row.food_region) for row in tree.itertuples()}
    area = {row["label"]: dict(row) for _, row in table[table["level"] == "area"].iterrows()}
    return country_of, place, area


def fits(country: str, row: dict[str, str], zone: str) -> bool:
    """True when an area label agrees with a country: the country is in the label's own area (the source's
    meaning: its African includes Morocco), or, for an area the code does not list, in the label's atlas zone."""
    from everflavor.cuisine import AREA_COUNTRIES
    members = AREA_COUNTRIES.get(row["maps_to"])
    return country in members if members is not None else row["atlas_zone"] == zone


def link(row: pd.Series, country_of: dict[str, str], place: dict[str, tuple[str, str]],
         area: dict[str, dict[str, str]]) -> dict[str, object]:
    """One recipe's links to the atlas, with the evidence and any conflict."""
    labels = label_list(row["cuisine_raw"])
    parents = {area[label]["within"] for label in labels if label in area and area[label]["within"]}
    areas = [area[label] for label in labels if label in area and label not in parents]   # the finer label wins
    given = str(row["origin_source"] or "unknown")
    out: dict[str, object] = {"country": "", "country_status": COUNTRY_STATUS.get(given, ""), "country_method": "",
                              "atlas_zone": "", "atlas_region": "", "region_method": "", "confidence": "",
                              "conflict": "", "labels": json.dumps(labels)}
    if given == "labeled":
        country, method = str(row["origin_country"]), "given by the source"
    else:
        named = {country_of[label] for label in labels if label in country_of}
        if len(named) > 1:
            out["conflict"] = "labels name several countries: " + ", ".join(sorted(named))
        country, method = (named.pop(), "cuisine label mapping") if len(named) == 1 else ("", "")
    if country:
        zone, region = place.get(country, ("", ""))
        misfits = sorted({a["maps_to"] for a in areas if not fits(country, a, zone)})
        if misfits:
            out["conflict"] = f"area label ({', '.join(misfits)}) outside the country ({country})"
        if method == "given by the source" or not misfits:   # a label's country waits while its labels disagree
            out.update(country=country, country_status="accepted", country_method=method, atlas_zone=zone,
                       atlas_region=region, region_method="the country's place in the atlas tree", confidence="high")
            return out
    zones = {a["atlas_zone"] for a in areas}
    regions = {a["atlas_region"] for a in areas if a["atlas_region"]}
    if len(zones) > 1:
        out["conflict"] = out["conflict"] or "area labels name several zones: " + ", ".join(sorted(zones))
    elif len(zones) == 1 and not out["conflict"]:
        confidence = min((a["confidence"] for a in areas), key=["high", "medium"].index)
        out.update(atlas_zone=zones.pop(), atlas_region=regions.pop() if len(regions) == 1 else "",
                   region_method="source label mapping", confidence=confidence)
    return out


def present(series: pd.Series) -> pd.Series:
    text = series.astype(str).str.strip()
    return series.notna() & ~text.isin(["", "nan", "None", "[]", "Unknown"])


def main() -> None:
    df = pd.concat([pd.read_parquet(DEMO / f"recipes_{s}.parquet", columns=COLUMNS) for s in ("train", "val", "test")],
                   ignore_index=True)
    country_of, place, area = load_tables()
    links = pd.DataFrame([link(row, country_of, place, area) for _, row in df.iterrows()], index=df.index)
    out = pd.concat([df[["recipe_id", "source"]], links], axis=1)
    out.to_parquet(OUT_LINKS, index=False)

    sources = pd.read_csv(SOURCES, dtype=str).fillna("")
    tiered = set(sources.loc[sources["recipe_tier"] != "", "source"])
    accepted = links["country_status"].eq("accepted") & links["country"].ne("")
    region = links["atlas_region"].ne("")
    zone = links["atlas_zone"].ne("")
    named = links["labels"].map(lambda text: any(label in country_of or label in area for label in json.loads(text)))
    cuisine = df["cuisine_labeled"].fillna(False).astype(bool) | named   # "american" is a cuisine the source names
    times = present(df["prep_minutes"]) & (present(df["cook_minutes"]) | present(df["minutes"]))
    measures = {
        "country backed by the source": accepted & links["country_method"].eq("given by the source"),
        "country from a cuisine label (new)": accepted & links["country_method"].eq("cuisine label mapping"),
        "country-backed (both)": accepted,
        "region-backed (an atlas region)": region,
        "zone only (a region of the world, no finer)": zone & ~region,
        "no geographic context": ~zone,
        "country from a model: needs review, not counted": links["country_status"].eq("needs_review"),
        "country from a title word: rejected": links["country_status"].eq("rejected"),
        "conflict recorded": links["conflict"].ne(""),
        "cuisine named by the source": cuisine,
        "discoverable (name, country, cuisine, region, source)": present(df["recipe_name"]) & accepted & cuisine
        & region & present(df["source"]),
        "region-discoverable (name, region, source; no country)": present(df["recipe_name"]) & ~accepted & region
        & present(df["source"]),
        "cookable (ingredients, instructions, servings, times)": present(df["ingredient_list"])
        & present(df["instructions"]) & present(df["servings"]) & times,
        "trusted (source tier, link to its page, no conflict)": df["source"].isin(tiered) & present(df["url"])
        & links["conflict"].eq(""),
    }
    srcs = sorted(set(df["source"]))
    sizes = {"all": len(df), **{s: int((df["source"] == s).sum()) for s in srcs}}
    table = {name: {"all": int(m.sum()), **{s: int(m[df["source"] == s].sum()) for s in srcs}}
             for name, m in measures.items()}
    regions = links.loc[region, "atlas_region"].value_counts().to_dict()
    zones = links.loc[zone, "atlas_zone"].value_counts().to_dict()
    report = {"built_on": date.today().isoformat(), "by": "scripts/knowledge/recipe_connections.py",
              "data": "data/demo", "labels": "data/reference/cuisine_labels.csv", "recipes": sizes,
              "measures": table, "zones": zones, "regions": regions}
    OUT_JSON.write_text(json.dumps(report, indent=1), encoding="utf-8")

    def cell(name: str, s: str) -> str:
        n = table[name][s]
        return f"{n:,} ({n / sizes[s]:.1%})" if sizes[s] else "0"

    lines = [f"# Recipe connections (audit, {report['built_on']})", "",
             ("How many live recipes (`data/demo/`) connect to the atlas: World, zone, region, country, cuisine. "
              "Built by `scripts/knowledge/recipe_connections.py` with the label table "
              "`data/reference/cuisine_labels.csv` (proposed, team to confirm); the numbers are in "
              "`data/knowledge/quality/recipe_connections.json` and each recipe's links, with their evidence, in "
              "`data/knowledge/recipe_geo_links.parquet`. Nothing is guessed: a country comes only from the source or "
              "a cuisine label naming one country; an area label gives a zone or region, never a country. Model and "
              "title-word countries follow review item 45 (kept for review, not counted)."), "",
             "| Measure | All | " + " | ".join(srcs) + " |", "|---|" + "---:|" * (len(srcs) + 1),
             "| Recipes | " + " | ".join(f"{sizes[s]:,}" for s in ["all", *srcs]) + " |"]
    lines += [f"| {name} | " + " | ".join(cell(name, s) for s in ["all", *srcs]) + " |" for name in table]
    base = json.loads(BASELINE.read_text(encoding="utf-8"))["measures"] if BASELINE.exists() else {}
    if base:
        before = {"country-backed": base["country given by the source"]["all"],
                  "region-backed": base["country given by the source"]["all"],
                  "no country and no region": base["no country"]["all"]}
        after = {"country-backed": table["country-backed (both)"]["all"],
                 "region-backed": table["region-backed (an atlas region)"]["all"],
                 "no country and no region": int((~accepted & ~region).sum())}
        lines += ["", "## Before and after the label table", "",
                  ("Before: the foundation baseline (`docs/audits/foundation_baseline.md`), where a region came only "
                  "through a source country. After: this run."), "",
                  "| Measure | Before | After |", "|---|---:|---:|"]
        lines += [f"| {k} | {before[k]:,} | {after[k]:,} |" for k in before]
        report["before_after"] = {"before": before, "after": after}
        OUT_JSON.write_text(json.dumps(report, indent=1), encoding="utf-8")
    lines += ["", "## Recipes by atlas zone", "", "| Zone | Recipes | Share |", "|---|---:|---:|"]
    lines += [f"| {z} | {n:,} | {n / sizes['all']:.1%} |" for z, n in zones.items()]
    lines += ["", "## Recipes by atlas region", "", "| Region | Recipes |", "|---|---:|"]
    lines += [f"| {r} | {n:,} |" for r, n in regions.items()]
    OUT_MD.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v["all"] for k, v in table.items()}, indent=1))


if __name__ == "__main__":
    main()
