"""Mpichi: 157 recipes from the Democratic Republic of the Congo, ready for the live site (CC BY 4.0).

The Mpichi dataset (https://github.com/Likeur/mpichi-dataset, data under CC BY 4.0, credit "Mpichi / Likeur",
https://mpichi.likeur.xyz) is a bilingual (French and English) set of Congolese home recipes with ingredients,
steps, times, servings and the region of the country. It adds African recipes, which the shared data has almost
none of (38 of 73,148 on 2026-12-03).

The English ingredient lines go through notebook 01's own code (`run_pipeline` as a recipe-list source,
`combine_sources`, the pet and pet-food exclusions, then `add_diet_profiles`), so every safety flag is set by the same rules as every other
recipe. The country is the dataset's own (`CD`), not guessed from a label. Photos are left out: Mpichi does not
redistribute them and each has its own licence.

1. Download (once): `recipes.jsonl` from the dataset's `data/` folder into `data/raw/mpichi/` (git-ignored).
2. Run from the project folder: `python scripts/knowledge/mpichi_recipes.py`. It writes
   `data/knowledge/mpichi_recipes.parquet`, which `scripts/demo_recipes.py` adds to the live site's data.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
RAW = ROOT / "data" / "raw" / "mpichi" / "recipes.jsonl"
OUT = ROOT / "data" / "knowledge" / "mpichi_recipes.parquet"
SOURCE = "mpichi"
COUNTRY = {"CD": "Democratic Republic of the Congo"}
ISO_MINUTES = re.compile(r"PT(?:(\d+)H)?(?:(\d+)M)?")


def iso_minutes(value: object) -> float | None:
    """Minutes in an ISO 8601 duration such as PT1H20M; None when there is none."""
    match = ISO_MINUTES.fullmatch(str(value or ""))
    if not match or not any(match.groups()):
        return None
    hours, minutes = match.groups()
    return float(int(hours or 0) * 60 + int(minutes or 0))


def split_for(slug: str) -> str:
    """A fixed split for each recipe from its slug (about 80/10/10), so reruns never move a recipe."""
    bucket = sum(map(ord, slug)) % 10
    return "test" if bucket == 0 else "val" if bucket == 1 else "train"


def raw_rows(records: list[dict]) -> pd.DataFrame:
    """The records as a recipe-list source: id, English name, English ingredient lines, a cuisine label."""
    rows = [{"recipe_id": r["slug"], "recipe_name": (r.get("names") or {}).get("en") or r["slug"],
             "ingredients": json.dumps((r.get("ingredients") or {}).get("en") or []), "cuisine": "congolese"}
            for r in records if (r.get("ingredients") or {}).get("en")]
    return pd.DataFrame(rows)


def build(records: list[dict]) -> pd.DataFrame:
    """The recipes with notebook 01's columns and flags, plus servings, times, steps, link, country and region."""
    from everflavor.diets import add_diet_profiles
    from everflavor.pipeline import (
        combine_sources,
        remove_excluded_recipes,
        run_pipeline,
    )
    table = run_pipeline(raw_rows(records), source="culinarydb")   # the recipe-list path: flags from the lines
    table, _, _ = combine_sources([table])   # vegan only if vegetarian, the quality columns, at least 2 ingredients
    table, _ = remove_excluded_recipes(table)
    table = add_diet_profiles(table)
    by_slug = {r["slug"]: r for r in records}
    slugs = table["recipe_id"].str.removeprefix("culinarydb_")
    table["recipe_id"] = SOURCE + "_" + slugs
    table["source"] = SOURCE
    table["url"] = [(by_slug[s].get("urls") or {}).get("en") for s in slugs]
    table["servings"] = [by_slug[s].get("servings") for s in slugs]
    table["prep_minutes"] = [iso_minutes(by_slug[s].get("prep_time_iso")) for s in slugs]
    table["cook_minutes"] = [iso_minutes(by_slug[s].get("cook_time_iso")) for s in slugs]
    table["minutes"] = table[["prep_minutes", "cook_minutes"]].sum(axis=1, min_count=1)
    table["instructions"] = ["\n".join((by_slug[s].get("steps") or {}).get("en") or []) for s in slugs]
    table["ingredient_lines"] = [json.dumps((by_slug[s].get("ingredients") or {}).get("en") or []) for s in slugs]
    table["origin_country"] = [COUNTRY.get(by_slug[s].get("country"), "Unknown") for s in slugs]
    table["origin_region"] = [((by_slug[s].get("region_label") or {}).get("en")) for s in slugs]
    table["origin_source"] = "dataset"
    table["split"] = [split_for(s) for s in slugs]
    return table.drop(columns=["flag_ingredients", "hf_health_labels"])   # working columns, not in the saved tables


def main() -> None:
    records = [json.loads(line) for line in RAW.read_text(encoding="utf-8").splitlines() if line.strip()]
    bad = {r.get("license") for r in records} - {"CC-BY-4.0"}
    if bad:
        raise SystemExit(f"Stopped: records under another licence: {bad}")
    table = build(records)
    table.to_parquet(OUT, index=False)
    print(f"{OUT.name}: {len(table)} of {len(records)} recipes, {table['split'].value_counts().to_dict()}")


if __name__ == "__main__":
    main()
