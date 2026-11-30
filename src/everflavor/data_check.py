"""Which data the app has, what is missing, and how to get it (hosting plan, 2026-11-30).

The app needs the recipe tables that notebook 01 builds in `data/processed/` (git-ignored: several sources may not
be republished, docs/sources.md). Without them it runs on the small demo data in git (`data/demo/`, what the live
site uses). The other files each add one feature; without one, that feature is quietly missing. `data_status`
says which edition is running and names every missing file with what it adds and how to get it, so a new computer
or a server shows a clear note instead of empty tabs. The same list is what `scripts/data_pack.py` packs.
"""
from __future__ import annotations

from pathlib import Path

# The recipe tables: all three, or the app falls back to the demo data
RECIPES = ["recipes_train.parquet", "recipes_val.parquet", "recipes_test.parquet"]
# file -> (what it adds, how to get it)
EXTRAS: dict[str, tuple[str, str]] = {
    "recipe_photos.parquet": ("the recipes' own photos", "scripts/recipe_extras.py"),
    "recipe_times.parquet": ("estimated cooking times", "scripts/recipe_extras.py"),
    "foodcom_details.parquet": ("Food.com servings and times", "scripts/recipe_details.py"),
    "foodcom_photos.parquet": ("Food.com recipe photos", "notebook 10"),
    "photo_check.parquet": ("hiding photos that do not show the dish", "scripts/recipe_photos/check_photos.py"),
    "photo_check_foodcom.parquet": ("the same check for Food.com photos", "scripts/recipe_photos/check_photos.py"),
    "dish_photos.parquet": ("free photos of a dish in general", "scripts/dish_photos/"),
    "places.parquet": ("the map of shops and restaurants", "notebook 03"),
    "usda_ingredient_nutrition.csv": ("the nutrition estimate in Check my recipe", "notebook 01"),
    "usda_portions.json": ("household weights for that estimate", "made by the app from the USDA zip, or demo_extras"),
}


def data_status(processed: str | Path, demo: str | Path) -> dict:
    """{"edition": "full", "demo" or "none", "folder": the one in use, "missing": [(file, adds, how), ...]}.

    "full": notebook 01's recipe tables are in `processed`; "demo": only `demo` has them; "none": neither (the app
    cannot start). `missing` lists the extras absent from the folder in use."""
    processed, demo = Path(processed), Path(demo)
    if all((processed / f).exists() for f in RECIPES):
        edition, folder = "full", processed
    elif all((demo / f).exists() for f in RECIPES):
        edition, folder = "demo", demo
    else:
        return {"edition": "none", "folder": None, "missing": [(f, "the recipes", "notebook 01") for f in RECIPES]}
    missing = [(f, adds, how) for f, (adds, how) in EXTRAS.items() if not (folder / f).exists()]
    return {"edition": edition, "folder": folder, "missing": missing}


def pack_files() -> list[str]:
    """The files of a data pack, in a fixed order: the recipe tables, then every extra."""
    return [*RECIPES, *EXTRAS]
