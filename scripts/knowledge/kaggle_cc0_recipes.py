"""Food.com recipes from the Kaggle set its uploader labels CC0, as facts only, for the live site (2026-12-03).

Source: "Food.com - Recipes and Reviews" by irkaal on Kaggle (licence on the dataset page: CC0-1.0), 522,517
recipes from Food.com. The original site's own terms were not checked, so, as decided by med27-coder on 2026-12-03
(docs/governance/public_data_policy.md), only facts go to the public repository: the name, the ingredient names (Food.com gives the amounts without units, so they are left out),
the nutrition per serving, the times, servings and category, and the link to the original page.
Instructions, descriptions, photos and author names stay out.

Which recipes: those not already in the shared data (same title), with at least two ingredients, regional ones
first (a cuisine named in Food.com's keywords or category), then the rest in Food.com's id order, up to `--limit`.
Every recipe goes through notebook 01's own code (`run_pipeline` as a recipe-list source, `combine_sources`, the
pet exclusions, `add_diet_profiles`), so its safety flags follow the same rules as every other recipe.

1. Download `recipes.parquet` of `irkaal/foodcom-recipes-and-reviews` into `data/raw/foodcom_reviews_cc0/`.
2. Run from the project folder: `python scripts/knowledge/kaggle_cc0_recipes.py --limit 125000`. It writes
   `data/knowledge/foodcom_cc0_recipes.parquet`, which `scripts/demo_recipes.py` adds to the live site's data.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
RAW = ROOT / "data" / "raw" / "foodcom_reviews_cc0" / "recipes.parquet"
OUT = ROOT / "data" / "knowledge" / "foodcom_cc0_recipes.parquet"
DEMO = ROOT / "data" / "demo"
SOURCE = "foodcom_cc0"
COLUMNS = ["RecipeId", "Name", "CookTime", "PrepTime", "TotalTime", "RecipeCategory", "Keywords",
           "RecipeIngredientParts", "Calories", "FatContent", "SodiumContent",
           "CarbohydrateContent", "ProteinContent", "RecipeServings"]   # amounts come without units: left out
ISO = re.compile(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:\d+S)?")
FRACTION = str.maketrans({"⁄": "/"})


def iso_minutes(value: object) -> float | None:
    """Minutes in an ISO 8601 duration such as PT1H20M; None when there is none."""
    match = ISO.fullmatch(str(value or ""))
    if not match or not any(match.groups()):
        return None
    hours, minutes = match.groups()
    return float(int(hours or 0) * 60 + int(minutes or 0))


def as_list(value: object) -> list[str]:
    """A list column (numpy array, list or None) as a list of clean strings; None items stay as ''."""
    if value is None or isinstance(value, float):
        return []
    return ["" if v is None else str(v).translate(FRACTION).strip() for v in list(value)]  # type: ignore[call-overload]


def title_key(names: pd.Series) -> pd.Series:
    """The same title key notebook 01 uses to find one recipe in two sources."""
    return names.astype(str).str.lower().str.replace(r"[^a-z0-9]+", " ", regex=True).str.strip()


def labels(row: pd.Series) -> str:
    """Food.com's keywords and category as one label list (stored as text), for the cuisine and the origin."""
    return json.dumps([label for label in [*as_list(row["Keywords"]), str(row["RecipeCategory"] or "")] if label])


def split_for(recipe_id: str) -> str:
    """A fixed split for each recipe from its id (about 80/10/10)."""
    bucket = sum(map(ord, recipe_id)) % 10
    return "test" if bucket == 0 else "val" if bucket == 1 else "train"


def choose(raw: pd.DataFrame, taken: set[str], limit: int) -> pd.DataFrame:
    """At most `limit` recipes not already taken, two ingredients or more, regional ones first."""
    from everflavor.pipeline import map_cuisine
    raw = raw.dropna(subset=["Name"]).copy()
    raw["key"] = title_key(raw["Name"])
    raw = raw[~raw["key"].isin(taken) & (raw["key"] != "")].drop_duplicates("key")
    raw = raw[[len([p for p in as_list(v) if p]) >= 2 for v in raw["RecipeIngredientParts"]]]
    if raw.empty:
        return raw
    raw["label_text"] = [labels(row) for _, row in raw.iterrows()]
    raw["regional"] = [map_cuisine(text) != "Other" for text in raw["label_text"]]
    raw = raw.sort_values(["regional", "RecipeId"], ascending=[False, True], kind="stable")
    return raw.head(max(limit, 0))


def build(raw: pd.DataFrame) -> pd.DataFrame:
    """The chosen recipes with notebook 01's columns and flags, the nutrition per serving and the facts above."""
    from everflavor.diets import add_diet_profiles
    from everflavor.pipeline import (
        combine_sources,
        remove_excluded_recipes,
        run_pipeline,
    )
    ids = raw["RecipeId"].astype("int64").astype(str)
    rows = pd.DataFrame({"recipe_id": ids.values, "recipe_name": raw["Name"].str.strip().values,
                         "ingredients": [json.dumps([p for p in as_list(v) if p]) for v in raw["RecipeIngredientParts"]],
                         "cuisine": raw["label_text"].values})
    table = run_pipeline(rows, source="culinarydb")   # the recipe-list path: flags from the ingredient names
    facts = raw.assign(recipe_id="culinarydb_" + ids).set_index("recipe_id")
    get = facts.reindex(table["recipe_id"])
    table["calories_per_serving"] = get["Calories"].to_numpy()
    table["fat_g"] = get["FatContent"].to_numpy()
    table["sodium_mg"] = get["SodiumContent"].to_numpy()
    table["carbs_g"] = get["CarbohydrateContent"].to_numpy()
    table["protein_g"] = get["ProteinContent"].to_numpy()
    table["servings"] = get["RecipeServings"].to_numpy()
    table["prep_minutes"] = [iso_minutes(v) for v in get["PrepTime"]]
    table["cook_minutes"] = [iso_minutes(v) for v in get["CookTime"]]
    table["minutes"] = [iso_minutes(v) for v in get["TotalTime"]]
    plain_ids = table["recipe_id"].str.removeprefix("culinarydb_")
    table["url"] = "https://www.food.com/recipe/" + plain_ids
    table["recipe_id"] = SOURCE + "_" + plain_ids
    table["source"] = SOURCE
    table["instructions"] = None   # facts only (public_data_policy.md)
    table["split"] = [split_for(i) for i in plain_ids]
    table, _, _ = combine_sources([table])   # vegan only if vegetarian, nutrition_plausible, at least 2 ingredients
    table, _ = remove_excluded_recipes(table)
    table = add_diet_profiles(table)
    return table.drop(columns=["flag_ingredients", "hf_health_labels"])


def shared_titles() -> set[str]:
    """Titles already in the live site's data, so no recipe comes twice."""
    table = pd.concat(pd.read_parquet(DEMO / f"recipes_{s}.parquet", columns=["recipe_name", "source"])
                      for s in ("train", "val", "test"))
    return set(title_key(table.loc[table["source"] != SOURCE, "recipe_name"]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=int, default=125_000)
    limit = parser.parse_args().limit
    raw = choose(pd.read_parquet(RAW, columns=COLUMNS), shared_titles(), limit)
    print(f"chosen: {len(raw):,} ({int(raw['regional'].sum()):,} regional)", flush=True)
    table = build(raw)
    table.to_parquet(OUT, index=False)
    print(f"{OUT.name}: {len(table):,} recipes, {table['split'].value_counts().to_dict()}, "
          f"{int(table['nutrition_plausible'].sum()):,} with plausible nutrition")


if __name__ == "__main__":
    main()
