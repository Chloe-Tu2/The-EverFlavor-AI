"""The foundation baseline: how searchable, source-backed, region-aware and complete the live recipes are.

Measures the success criteria of the foundation handoff (med27-coder, 2026-12-03) on the live site's data
(`data/demo/`), by source, so every later run can be compared with this one. Counts only: no recipe changes.

    python scripts/knowledge/foundation_report.py   # docs/audits/foundation_baseline.md, data/knowledge/quality/foundation_baseline.json

What counts (nothing is guessed):
- cuisine-linked: the source names a cuisine (`cuisine_labeled`);
- country-linked, by evidence: `labeled` (the source gives it) passes the normalization criteria; `named` (a title
  word) and `predicted` (a model) are counted apart because the criteria fail them (a decision for the team);
- region-linked: the source names a region (`origin_region`);
- provenance: the recipe's source has a row in `data/reference/recipe_sources.csv` with a tier, a retrieval note
  and a review status, and the recipe links to its own page;
- completeness: ingredients, measurements (a written line with an amount), servings, prep time, cook time (or a
  total time) and instructions, one point each; the score is the share of the six;
- ingredient normalization: the share of ingredient mentions that have an id (`ingredient_id_for`) and how many
  distinct ids there are; merging aliases into canonical ingredients waits for the team's review.
"""
from __future__ import annotations

import json
import math
import re
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
DEMO = ROOT / "data" / "demo"
SOURCES = ROOT / "data" / "reference" / "recipe_sources.csv"
OUT_JSON = ROOT / "data" / "knowledge" / "quality" / "foundation_baseline.json"
OUT_MD = ROOT / "docs" / "audits" / "foundation_baseline.md"
FIELDS = ("ingredients", "measurements", "servings", "prep time", "cook or total time", "instructions")
AMOUNT = re.compile(r"\d")


def present(series: pd.Series) -> pd.Series:
    """True where a value is there and not a placeholder."""
    text = series.astype(str).str.strip()
    return series.notna() & ~text.isin(["", "nan", "None", "[]", "Unknown"])


def measured(lines: object) -> bool:
    """True when at least one written ingredient line holds an amount."""
    if lines is None or (isinstance(lines, float) and math.isnan(lines)):
        return False
    items = json.loads(lines) if isinstance(lines, str) and lines.startswith("[") else list(lines)  # type: ignore[arg-type]
    return any(AMOUNT.search(str(item)) for item in items)


def column(df: pd.DataFrame, name: str) -> pd.Series:
    return df[name] if name in df else pd.Series(None, index=df.index, dtype=object)


def recipe_checks(df: pd.DataFrame) -> dict[str, pd.Series]:
    """One true/false series per measure, aligned with `df`."""
    sources = pd.read_csv(SOURCES, dtype=str).fillna("")
    backed = set(sources.loc[(sources["recipe_tier"] != "") & (sources["retrieved"] != "")
                             & (sources["review_status"] != ""), "source"])
    origin = column(df, "origin_source").fillna("unknown")
    n_ing = df["ingredient_list"].map(lambda v: 0 if v is None or isinstance(v, float) else len(v))
    checks = {
        "cuisine named by the source": column(df, "cuisine_labeled").fillna(False).astype(bool),
        "country given by the source": origin.eq("labeled"),
        "country from a title word (criteria: fail)": origin.eq("named"),
        "country predicted by a model (criteria: fail)": origin.eq("predicted"),
        "no country": origin.eq("unknown"),
        "region named by the source": present(column(df, "origin_region")),
        "source documented (tier, retrieval, review status)": df["source"].isin(backed),
        "link to the recipe's own page": present(column(df, "url")),
        "ingredients": n_ing > 0,
        "measurements": column(df, "ingredient_lines").map(measured).fillna(False).astype(bool),
        "servings": present(column(df, "servings")),
        "prep time": present(column(df, "prep_minutes")),
        "cook or total time": present(column(df, "cook_minutes")) | present(column(df, "minutes")),
        "instructions": present(column(df, "instructions")),
    }
    checks["complete (all six fields)"] = pd.concat([checks[f] for f in FIELDS], axis=1).all(axis=1)
    return checks


def ingredient_coverage(df: pd.DataFrame) -> dict[str, int]:
    """Ingredient mentions with an id, and the distinct names and ids."""
    from everflavor.domain.loaders import ingredient_id_for
    names = pd.Series([n for items in df["ingredient_list"] if items is not None for n in items], dtype=object)
    distinct = names.value_counts()
    ids = {name: ingredient_id_for(name) for name in distinct.index}
    with_id = sum(int(count) for name, count in distinct.items() if ids[name])
    return {"mentions": int(distinct.sum()), "mentions_with_id": with_id, "distinct_names": len(distinct),
            "distinct_ids": len({i for i in ids.values() if i}), "canonical_merges_reviewed": 0}


def main() -> None:
    df = pd.concat([pd.read_parquet(DEMO / f"recipes_{s}.parquet") for s in ("train", "val", "test")], ignore_index=True)
    checks = recipe_checks(df)
    sources = sorted(set(df["source"]))
    sizes = {"all": len(df), **{s: int((df["source"] == s).sum()) for s in sources}}
    table = {name: {"all": int(m.sum()), **{s: int(m[df["source"] == s].sum()) for s in sources}}
             for name, m in checks.items()}
    score = pd.concat([checks[f] for f in FIELDS], axis=1).mean(axis=1) * 100
    scores = {"all": round(float(score.mean()), 1),
              **{s: round(float(score[df["source"] == s].mean()), 1) for s in sources}}
    out = {"built_on": date.today().isoformat(), "by": "scripts/knowledge/foundation_report.py", "data": "data/demo",
           "recipes": sizes, "measures": table, "completeness_score": scores,
           "ingredients": ingredient_coverage(df)}
    OUT_JSON.write_text(json.dumps(out, indent=1), encoding="utf-8")

    def cell(name: str, s: str) -> str:
        n = table[name][s]
        return f"{n:,} ({n / sizes[s]:.0%})" if sizes[s] else "0"

    ing = out["ingredients"]
    lines = [f"# Foundation baseline (audit, {out['built_on']})", "",
             ("How searchable, source-backed, region-aware and complete the live site's recipes are, by source. "
              "Counts only: no recipe was changed. Built by `scripts/knowledge/foundation_report.py` on `data/demo/`; "
              "the numbers are in `data/knowledge/quality/foundation_baseline.json`. Every later run is compared "
              "with this one (the success criteria of the foundation handoff, 2026-12-03)."), "",
             "| Measure | All | " + " | ".join(sources) + " |",
             "|---|" + "---:|" * (len(sources) + 1),
             "| Recipes | " + " | ".join(f"{sizes[s]:,}" for s in ["all", *sources]) + " |"]
    lines += [f"| {name} | " + " | ".join(cell(name, s) for s in ["all", *sources]) + " |" for name in table]
    lines += ["| **completeness score (share of the six fields)** | "
              + " | ".join(f"{scores[s]}" for s in ["all", *sources]) + " |", "",
              "## Ingredients", "",
              (f"{ing['mentions']:,} ingredient mentions; {ing['mentions_with_id']:,} have an id, "
               f"({ing['mentions_with_id'] / ing['mentions']:.0%}), but an id is only the name's normalized spelling today: "
               f"{ing['distinct_names']:,} distinct names give {ing['distinct_ids']:,} ids. No alias has been merged into a canonical ingredient yet: merges are "
               "proposed with their method and wait for the team's review."), "",
              "## What it means", "",
              ("- Only a country the source gives passes the normalization criteria. Countries from a title word or "
               "a model come from notebook 01; whether to keep, mark or drop them is for the team to decide."),
              ("- Missing fields are missing in the sources, not lost: filling them needs a source that has them, "
               "never writing them.")]
    OUT_MD.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"recipes": sizes["all"], "completeness_score": scores["all"], "ingredients": ing}))


if __name__ == "__main__":
    main()
