"""The answer words of every review sheet are read the same way (src/everflavor/review_words.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from everflavor.review_words import answered, verdict


def test_the_usual_words_fold_into_three_answers() -> None:
    for word in ("yes", "Keep", " add ", "OK", "approved"):
        assert verdict(word) == "yes"
    for word in ("no", "DROP", "skip", "wrong", "reject"):
        assert verdict(word) == "no"
    assert verdict("fix") == "fix"


def test_a_typo_or_an_empty_cell_never_counts_as_an_answer() -> None:
    for word in ("", None, "nan", "kep", "maybe", float("nan")):
        assert verdict(word) == ""


def test_an_answer_needs_a_reviewer() -> None:
    assert answered({"verdict": "yes", "reviewer": "Eva"})
    assert not answered({"verdict": "yes", "reviewer": " "})
    assert not answered({"verdict": "", "reviewer": "Eva"})
    assert answered({"keep": "no", "reviewer": "Eva"}, column="keep")
