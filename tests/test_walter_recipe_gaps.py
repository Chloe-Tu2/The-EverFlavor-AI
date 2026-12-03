"""Walter's recipe knowledge (scripts/knowledge/walter_recipe_gaps.py): each recipe question is answered only from
the best recipe's sourced fields, and a dish with no recipe answers none of them."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "knowledge"))

import walter_recipe_gaps as wrg


def test_recipe_questions_follow_the_best_recipes_gaps() -> None:
    row = {"recipes": 2, "gaps": ["missing measurements", "missing prep time", "missing source link"]}
    got = wrg.recipe_answers(row)
    assert got == {"ingredients": True, "how much of each": False, "servings": True, "how long": True}
    assert not wrg.recipe_answers({**row, "gaps": ["missing prep time", "missing cook time"]})["how long"]


def test_a_dish_without_a_recipe_answers_no_recipe_question() -> None:
    assert not any(wrg.recipe_answers({"recipes": 0, "gaps": ["no recipe"]}).values())


def test_the_committed_report_counts_every_dish_once() -> None:
    gaps = json.loads((ROOT / "data" / "knowledge" / "quality" / "walter_recipe_gaps.json").read_text(encoding="utf-8"))
    debt = json.loads((ROOT / "data" / "knowledge" / "quality" / "recipe_debt.json").read_text(encoding="utf-8"))
    assert all(0 <= v <= debt["dishes"] for v in gaps["answered_per_question"].values())
    assert len({d["qid"] for d in gaps["dishes"]}) == len(gaps["dishes"])
