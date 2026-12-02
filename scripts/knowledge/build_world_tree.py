"""The World Explorer's one tree: the UN's M49 regions on top, our Food Taxonomy's food regions under them.

Each row is one country or territory with its M49 path (region, sub-region, intermediate region) and, when the
Food Taxonomy has it, its food zone and food region (Levant, Maghreb...). Places the taxonomy lacks (Greenland,
Hong Kong, Reunion...) are kept with an empty food region: never hidden, only without dishes yet. The Food
Taxonomy itself is not changed; this file sits beside it.

Inputs, all already in the project:
- `data/knowledge/atlas/regions.json`: each place's M49 continent and smallest region, from Unicode CLDR
  (`scripts/knowledge/fetch_regions.py`).
- `database/seeds/001_m49_regions.sql`: the official M49 codes and names, and which region holds which.
- `data/knowledge/coverage/country_coverage.json`: each country's ISO code and name, and its taxonomy place.
- `data/reference/food_taxonomy.csv`: the food zones and regions.

    python scripts/knowledge/build_world_tree.py    # data/reference/world_tree.csv
"""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGIONS = ROOT / "data" / "knowledge" / "atlas" / "regions.json"
SEED = ROOT / "database" / "seeds" / "001_m49_regions.sql"
COVERAGE = ROOT / "data" / "knowledge" / "coverage" / "country_coverage.json"
TAXONOMY = ROOT / "data" / "reference" / "food_taxonomy.csv"
OUT = ROOT / "data" / "reference" / "world_tree.csv"

# CLDR codes that are not M49 areas of their own: Ceuta and Melilla, the Canary Islands (both part of Spain in
# M49) and "Outlying Oceania" (a CLDR grouping).
NOT_M49_AREAS = {"EA", "IC", "QO"}
# Places CLDR puts in an M49 region although the UN's M49 list has no entry for them. Shown like any place; the
# note only says where the placement comes from (political status is a review question, not decided here).
CLDR_ONLY = {"XK": "Not in the UN M49 list; placed by Unicode CLDR",
             "TW": "Not in the UN M49 list; placed by Unicode CLDR"}
COLUMNS = ("iso", "place", "m49_region", "m49_subregion", "m49_intermediate", "food_zone", "food_region",
           "taxonomy_slug", "note")


def m49_regions() -> dict[str, dict[str, str]]:
    """M49 code -> {name, level, parent code}, read from the database seed (one source of truth)."""
    rows = re.findall(r"\('(\w+)', '(\d{3})', '([^']+)', (\d), (?:'(\w+)'|NULL)\)", SEED.read_text(encoding="utf-8"))
    code_of = {slug: code for slug, code, *_ in rows}
    return {code: {"name": name, "level": level, "parent": code_of.get(parent, "")}
            for _slug, code, name, level, parent in rows}


def build() -> list[dict[str, str]]:
    m49 = m49_regions()
    regions = json.loads(REGIONS.read_text(encoding="utf-8"))["countries"]
    coverage = {c["iso"]: c for c in json.loads(COVERAGE.read_text(encoding="utf-8"))["countries"] if c["iso"]}
    with TAXONOMY.open(encoding="utf-8") as f:
        tax = list(csv.DictReader(f))
    by_slug = {r["slug"]: r for r in tax}
    country_slug = {r["name"]: r["slug"] for r in tax if r["level"] == "country"}

    out = []
    for iso, place in sorted(regions.items()):
        if iso in NOT_M49_AREAS:
            continue
        smallest = m49.get(place["subregion_m49"])
        if smallest is None or smallest["level"] == "1":            # placed straight under a continent
            raise SystemExit(f"{iso}: no M49 sub-region for {place['subregion']}")
        if smallest["level"] == "3":
            sub, inter = m49[smallest["parent"]]["name"], smallest["name"]
        else:
            sub, inter = smallest["name"], ""
        cov = coverage.get(iso, {})
        slug = country_slug.get(cov.get("country", ""), "") if cov.get("in_taxonomy") else ""
        region = by_slug[by_slug[slug]["parent"]] if slug else None
        zone = by_slug[region["parent"]] if region and region["level"] == "region" else region
        out.append({"iso": iso, "place": cov.get("country") or place.get("name", iso),
                    "m49_region": m49[place["continent_m49"]]["name"], "m49_subregion": sub,
                    "m49_intermediate": inter, "food_zone": zone["name"] if zone else "",
                    "food_region": region["name"] if region and region["level"] == "region" else "",
                    "taxonomy_slug": slug, "note": CLDR_ONLY.get(iso, "")})
    return out


def main() -> None:
    rows = build()
    with OUT.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    spread: dict[str, set[str]] = defaultdict(set)
    for r in rows:
        if r["food_region"]:
            spread[r["food_region"]].add(r["m49_intermediate"] or r["m49_subregion"])
    print(f"{len(rows)} places: {sum(1 for r in rows if r['taxonomy_slug'])} in the Food Taxonomy, "
          f"{sum(1 for r in rows if not r['taxonomy_slug'])} new (no food region yet)")
    for name, subs in sorted(spread.items()):
        if len(subs) > 1:
            print(f"  food region across M49 areas: {name}: {', '.join(sorted(subs))}")


if __name__ == "__main__":
    main()
