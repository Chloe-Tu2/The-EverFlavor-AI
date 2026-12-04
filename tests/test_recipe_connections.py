"""The atlas links map evidence and never guess (scripts/knowledge/recipe_connections.py, 2026-12-03)."""
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("recipe_connections", ROOT / "scripts" / "knowledge" / "recipe_connections.py")
assert SPEC is not None and SPEC.loader is not None
rc = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(rc)
TABLES = rc.load_tables()


def links(labels: str, country: str = "Unknown", given: str = "unknown") -> dict:
    row = pd.Series({"cuisine_raw": labels, "origin_country": country, "origin_source": given})
    return rc.link(row, *TABLES)


def test_an_area_label_gives_a_region_and_never_a_country():
    out = links('["nordic", "easy"]')
    assert out["country"] == "" and out["atlas_region"] == "Nordic Countries" and out["atlas_zone"] == "Europe"
    assert out["region_method"] == "source label mapping"
    assert links("caribbean")["atlas_region"] == "Caribbean Islands"


def test_a_zone_wide_label_gives_the_zone_only():
    out = links('["european"]')
    assert (out["atlas_zone"], out["atlas_region"], out["country"]) == ("Europe", "", "")


def test_the_finer_label_wins_over_the_label_it_sits_under():
    out = links('["asian", "southwest asia (middle east)"]')
    assert out["conflict"] == "" and out["atlas_zone"] == "Middle East & North Africa"
    assert links('["european", "british isles"]')["atlas_region"] == "British Isles"


def test_a_source_country_stays_and_its_region_comes_from_the_atlas_tree():
    out = links('["moroccan", "african"]', "Morocco", "labeled")   # the source's African includes Morocco
    assert (out["country"], out["country_status"], out["conflict"]) == ("Morocco", "accepted", "")
    assert out["atlas_region"] == "North Africa"


def test_conflicts_are_kept_and_nothing_is_chosen():
    two = links('["polish", "german"]')
    assert two["country"] == "" and "several countries" in two["conflict"]
    given = links('["european"]', "Canada", "labeled")   # the source's own country stays; the conflict is noted
    assert given["country"] == "Canada" and "outside the country" in given["conflict"]
    label = links('["southwestern u.s.", "european"]')   # a label's country waits while the labels disagree
    assert label["country"] == "" and label["conflict"]
    assert links('["european", "caribbean"]')["atlas_zone"] == ""


def test_a_single_country_label_maps_to_that_country():
    out = links('["southwestern u.s.", "easy"]')
    assert (out["country"], out["country_method"]) == ("United States", "cuisine label mapping")


@pytest.mark.parametrize(("given", "status"), [("predicted", "needs_review"), ("named", "rejected")])
def test_model_and_title_countries_follow_review_item_45(given, status):
    out = links("[]", "Australia", given)
    assert out["country"] == "" and out["country_status"] == status


def test_every_label_row_is_proposed_with_a_method_and_points_into_the_atlas():
    table = pd.read_csv(ROOT / "data" / "reference" / "cuisine_labels.csv", dtype=str).fillna("")
    tree = pd.read_csv(ROOT / "data" / "reference" / "world_tree.csv", dtype=str).fillna("")
    assert table["label"].is_unique and set(table["level"]) <= {"area", "country", "none"}
    assert table["status"].str.contains("team to confirm").all() and (table["method"] != "").all()
    areas = table[table["level"] == "area"]
    assert set(areas["atlas_zone"]) <= set(tree["food_zone"])
    assert set(areas["atlas_region"]) - {""} <= set(tree["food_region"])
    assert set(table["within"]) - {""} <= set(table["label"])
