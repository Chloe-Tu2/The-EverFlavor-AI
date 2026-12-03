"""Recipe provenance and stated temperatures (scripts/knowledge/recipe_provenance.py): temperatures are read only
as the steps state them, cups are not mistaken for Celsius, and every source in our tables has a provenance row."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "knowledge"))

import recipe_provenance as rp


def test_temperatures_as_the_steps_state_them() -> None:
    for text in ["bake at 375 degrees f for 40 minutes", "preheat oven to 450f", "set oven to 350 degrees",
                 "preheat oven to 375", "roast at 180 \u00b0C", "gas mark 4 for an hour"]:
        assert rp.states_temperature(text), text
    for plain in ["add 12 c sugar", "simmer for 20 minutes", "a 13 x 9 pan"]:
        assert not rp.states_temperature(plain), plain
    assert not rp.states_temperature(None)


def test_doneness_needs_an_internal_temperature_or_a_thermometer() -> None:
    assert rp.states_doneness("cook until a meat thermometer reads 165")
    assert rp.states_doneness("roast until the internal temperature is 145 F")
    assert not rp.states_doneness("bake at 350 degrees until golden")


def test_every_source_has_a_tier_and_a_licence() -> None:
    with (ROOT / "data" / "reference" / "recipe_sources.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert {r["source"] for r in rows} >= {"foodcom", "huggingface", "culinarydb", "themealdb"}
    assert all(r["evidence_tier"] in "ABCD" and r["licence"] and r["review_status"] for r in rows)
