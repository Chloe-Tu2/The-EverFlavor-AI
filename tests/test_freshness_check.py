"""The Fresh check's answer rule (src/everflavor/freshness_check.py): cautious, and silent on unknown items."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from everflavor import freshness_check as fc
from everflavor.freshness import SAFETY_NOTE


def test_a_clear_fresh_photo_looks_fresh_and_never_says_safe() -> None:
    out = fc.verdict([[0.9, 0.08, 0.02]] * 3)
    assert out["state"] == "fresh" and out["agree"] and out["note"] == SAFETY_NOTE
    assert "safe" not in out["text"].lower()


def test_some_spoiled_probability_is_enough_to_say_spoiled() -> None:
    # fresh is the top state, but a quarter spoiled already tips the answer to caution
    assert fc.verdict([[0.6, 0.1, 0.3]] * 3)["state"] == "spoiled"


def test_disagreeing_or_unclear_models_say_not_sure() -> None:
    assert fc.verdict([[0.8, 0.15, 0.05], [0.2, 0.75, 0.05], [0.8, 0.15, 0.05]])["state"] == "unsure"
    assert fc.verdict([[0.5, 0.4, 0.1]] * 3)["state"] == "unsure"
    assert fc.verdict([[0.1, 0.85, 0.05]] * 3)["state"] == "aging"


def test_an_item_the_models_never_learned_gets_no_score() -> None:
    out = fc.check_photo(object(), "produce", "durian")   # never opened: no model is loaded
    assert out["state"] == "not checked" and out["note"] == SAFETY_NOTE


def test_no_models_installed_means_none_listed(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(fc, "MODEL_DIR", tmp_path / "missing")
    assert fc.models_for("produce") == []


def test_a_photo_that_does_not_show_the_food_gets_no_score(monkeypatch) -> None:
    monkeypatch.setattr(fc, "subject_check", lambda image, group: False)
    monkeypatch.setattr(fc, "score", lambda image, group: (_ for _ in ()).throw(AssertionError("scored")))
    assert fc.check_photo(object(), "produce", "apple")["state"] == "not checked"
