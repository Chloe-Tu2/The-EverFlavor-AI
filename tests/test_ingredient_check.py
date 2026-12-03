"""Ingredient check (src/everflavor/ingredient_check.py, testing phase): the verdict only ever adds caution, an
unclear photo says so, and every answer keeps the note that a photo never shows food is safe to eat."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from everflavor import ingredient_check as ic
from everflavor.freshness import SAFETY_NOTE


def test_spoiled_wins_whenever_its_share_reaches_the_caution_line() -> None:
    assert ic.decide({"fresh": 0.65, "aging": 0.05, "spoiled": 0.30}, True) == "spoiled"
    assert ic.decide({"fresh": 0.0, "aging": 0.5, "spoiled": 0.5}, False) == "spoiled"


def test_unclear_or_disagreeing_photos_are_unsure() -> None:
    assert ic.decide({"fresh": 0.55, "aging": 0.4, "spoiled": 0.05}, True) == "unsure"
    assert ic.decide({"fresh": 0.9, "aging": 0.05, "spoiled": 0.05}, False) == "unsure"
    assert ic.decide({"fresh": 0.9, "aging": 0.05, "spoiled": 0.05}, True) == "fresh"
    assert ic.decide({"fresh": 0.1, "aging": 0.8, "spoiled": 0.1}, True) == "aging"


def test_every_verdict_has_words_and_items_map_to_trained_groups() -> None:
    assert set(ic.VERDICTS) == {"fresh", "aging", "spoiled", "unsure"}
    assert set(ic.ITEMS.values()) == set(ic.TEST_SCORES) == {"produce", "fish"}
    assert ic.Look("produce", "fresh", "t", "a", {}, True).note == SAFETY_NOTE


def test_a_real_photo_when_the_models_are_here() -> None:
    ok, why = ic.available()
    if not ok:
        pytest.skip(why)
    from PIL import Image
    seen = ic.look(Image.new("RGB", (300, 300), (200, 40, 30)), "produce")
    assert seen.verdict in ic.VERDICTS and abs(sum(seen.shares.values()) - 1) < 1e-4
