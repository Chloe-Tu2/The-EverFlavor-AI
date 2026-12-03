"""Recipe debt (scripts/knowledge/recipe_debt.py): each part checked on its own, the levels 0-6, the score, the
flags for out-of-range values, and only levels 5 and 6 counting as complete."""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "knowledge"))

import recipe_debt

STEPS = "Wash the rice, fry the onions and tomato base, then simmer everything until tender."


def frame(**overrides: list) -> pd.DataFrame:
    row = {"source": ["foodcom"], "ingredient_list": [["rice", "tomato", "onion"]], "instructions": [STEPS],
           "servings": [4.0], "servings_listed": [None], "prep_minutes": [15.0], "cook_minutes": [45.0],
           "url": ["https://example.org/r/1"]}
    row.update(overrides)
    return pd.DataFrame(row)


def test_a_full_recipe_without_measurements_stops_at_level_4() -> None:
    g = recipe_debt.recipe_gaps(frame()).iloc[0]
    assert g["level"] == 4 and g["missing measurements"] and g["score"] == 80     # all but measurements (20 of 100)


def test_each_level_needs_the_ones_below() -> None:
    assert recipe_debt.recipe_gaps(frame(ingredient_list=[[]])).iloc[0]["level"] == 0
    assert recipe_debt.recipe_gaps(frame(instructions=[""])).iloc[0]["level"] == 1
    assert recipe_debt.recipe_gaps(frame(servings=[None])).iloc[0]["level"] == 2
    assert recipe_debt.recipe_gaps(frame(cook_minutes=[None])).iloc[0]["level"] == 3


def test_out_of_range_values_count_as_missing_and_are_flagged() -> None:
    g = recipe_debt.recipe_gaps(frame(servings=[500.0], prep_minutes=[0.0], cook_minutes=[80 * 60.0],
                                      ingredient_list=[["rice", "Rice"]])).iloc[0]
    assert g["servings out of range"] and g["prep time out of range"] and g["cook time out of range"]
    assert g["missing servings"] and g["missing prep time"] and g["missing cook time"]
    assert g["duplicate ingredients"]
    assert not recipe_debt.recipe_gaps(frame(cook_minutes=[0.0])).iloc[0]["cook time out of range"]   # no-cook


def test_the_committed_audit_follows_the_rule() -> None:
    debt = json.loads((ROOT / "data" / "knowledge" / "quality" / "recipe_debt.json").read_text(encoding="utf-8"))
    assert sum(debt["per_level"].values()) == debt["dishes"]
    assert debt["recipe_complete"] == debt["per_level"]["5"] + debt["per_level"]["6"]
    assert all((r["level"] >= 5) == (r["status"] == "recipe complete") for r in debt["rows"])


def test_debt_counts_missing_parts_and_a_dish_without_recipe_owes_all() -> None:
    assert recipe_debt.dish_debt(["no recipe"]) == len(recipe_debt.GAPS)
    assert recipe_debt.dish_debt(["missing measurements", "missing source link"]) == 2
    rows = [{"recipes": 1, "score": 95, "debt": 1, "country": "Peru", "cuisine_family": "Latin"},
            {"recipes": 0, "score": 0, "debt": 7, "country": "Peru", "cuisine_family": ""},
            {"recipes": 2, "score": 40, "debt": 4, "country": "Chad", "cuisine_family": "African"}]
    s = recipe_debt.summary(rows, pd.Series([95.0, 40.0, 60.0]))
    assert s["total_debt"] == 12 and s["at_least_90"] == 1 and s["under_50"] == 1
    assert s["average_dish_score"] == 67.5 and s["average_recipe_score"] == 65.0
    by = recipe_debt.debt_by(rows, "country")
    assert by[0]["country"] == "Peru" and by[0]["debt"] == 8 and by[0]["average_score"] == 95.0


def test_the_committed_audit_adds_up_its_debt() -> None:
    debt = json.loads((ROOT / "data" / "knowledge" / "quality" / "recipe_debt.json").read_text(encoding="utf-8"))
    assert debt["summary"]["total_debt"] == sum(r["debt"] for r in debt["rows"])
    assert sum(debt["summary"]["bands"].values()) == debt["with_a_recipe"]


def test_one_total_time_counts_and_a_measured_page_reaches_level_5() -> None:
    g = recipe_debt.recipe_gaps(frame(source=["wikibooks"], prep_minutes=[None], cook_minutes=[None], minutes=[60.0],
                                      measured=[True])).iloc[0]
    assert not g["missing prep time"] and not g["missing cook time"] and not g["missing measurements"]
    assert g["level"] == 5 and g["score"] == 100
    g = recipe_debt.recipe_gaps(frame(prep_minutes=[None], cook_minutes=[None], minutes=[None])).iloc[0]
    assert g["missing prep time"] and g["missing cook time"] and g["level"] == 3 and g["score"] == 60
