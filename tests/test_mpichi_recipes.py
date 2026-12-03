"""Mpichi's Congolese recipes go through notebook 01's flag code and keep the dataset's own country and times."""
import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("mpichi_recipes", ROOT / "scripts" / "knowledge" / "mpichi_recipes.py")
assert spec and spec.loader
mpichi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mpichi)

RECORD = {"slug": "test-stew", "names": {"en": "Peanut chicken stew"}, "country": "CD",
          "region_label": {"en": "Kinshasa"}, "servings": 4, "prep_time_iso": "PT15M", "cook_time_iso": "PT1H10M",
          "ingredients": {"en": ["1 chicken, cut up", "200 g peanut butter", "2 onions", "1 tsp salt"]},
          "steps": {"en": ["Brown the chicken.", "Simmer with the peanut sauce."]},
          "urls": {"en": "https://mpichi.likeur.xyz/en/recettes/test-stew/"}, "license": "CC-BY-4.0"}


def test_iso_minutes_and_fixed_splits():
    assert mpichi.iso_minutes("PT1H10M") == 70 and mpichi.iso_minutes("PT25M") == 25
    assert mpichi.iso_minutes("") is None and mpichi.iso_minutes(None) is None and mpichi.iso_minutes("PT") is None
    assert mpichi.split_for("test-stew") == mpichi.split_for("test-stew") in {"train", "val", "test"}


def test_a_record_gets_the_same_flags_as_any_recipe_and_its_own_country():
    row = mpichi.build([RECORD]).iloc[0]
    assert row["source"] == "mpichi" and row["recipe_id"] == "mpichi_test-stew"
    assert row["contains_peanut"] and row["contains_poultry"] and not row["vegetarian"]   # flags only add cautions
    assert row["origin_country"] == "Democratic Republic of the Congo" and row["origin_region"] == "Kinshasa"
    assert (row["prep_minutes"], row["cook_minutes"], row["minutes"]) == (15, 70, 85) and row["servings"] == 4
    assert row["url"].startswith("https://mpichi.likeur.xyz/") and "Simmer" in row["instructions"]


def test_the_committed_table_matches_the_live_data():
    table = pd.read_parquet(ROOT / "data" / "knowledge" / "mpichi_recipes.parquet")
    assert len(table) == 157 and set(table["source"]) == {"mpichi"} and table["recipe_id"].is_unique
    demo = pd.concat(pd.read_parquet(ROOT / "data" / "demo" / f"recipes_{s}.parquet", columns=["source"])
                     for s in ("train", "val", "test"))
    assert int((demo["source"] == "mpichi").sum()) == len(table)
