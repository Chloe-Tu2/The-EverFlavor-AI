"""The foundation baseline counts only what is there, and keeps title and model countries apart."""
import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("foundation_report", ROOT / "scripts" / "knowledge" / "foundation_report.py")
assert spec and spec.loader
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


def test_checks_count_evidence_and_fields_without_guessing():
    df = pd.DataFrame({"source": ["mpichi", "foodcom_cc0", "huggingface"],
                       "origin_source": ["labeled", "unknown", "predicted"],
                       "ingredient_list": [["salt", "rice"], ["egg"], None],
                       "ingredient_lines": ['["1 cup rice"]', None, '["rice"]'],
                       "servings": [4, None, 2], "prep_minutes": [10, None, None], "cook_minutes": [20, None, None],
                       "minutes": [30, 15, None], "instructions": ["Boil.", None, ""],
                       "url": ["https://a", "https://b", None], "cuisine_labeled": [True, False, True]})
    checks = report.recipe_checks(df)
    assert list(checks["country given by the source"]) == [True, False, False]
    assert list(checks["country predicted by a model (criteria: fail)"]) == [False, False, True]
    assert list(checks["measurements"]) == [True, False, False]
    assert list(checks["cook or total time"]) == [True, True, False]
    assert list(checks["instructions"]) == [True, False, False]
    assert list(checks["complete (all six fields)"]) == [True, False, False]
    assert checks["source documented (tier, retrieval, review status)"].all()   # all three have a sources row
