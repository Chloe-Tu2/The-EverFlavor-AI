"""Wikibooks Cookbook audit (scripts/knowledge/wikibooks_cookbook.py): values are read as written, a range of
servings stays a range, a page that contradicts itself is listed as a conflict, and a recipe counts as measured
only when most of its ingredient lines carry an amount."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "knowledge"))

import wikibooks_cookbook as wb

PAGE = """{{Recipe summary
| Category = Rice recipes
| Servings = 4\u20136
| Time = 1 hour 30 minutes
| Difficulty = 2
}}
{{recipe
|servings=6
|time=1 hour 30 minutes
}}
== Ingredients ==
*2 [[Cookbook:Cup|cups]] (400 g) [[Cookbook:Rice|rice]]
*3 [[Cookbook:Tablespoon|tbsp]] tomato paste
*\u00bd cup oil
*Salt to taste

== Procedure ==
# Heat the oil and fry the paste.
# Bake at 180 \u00b0C for 40 minutes.

[[Category:Nigerian recipes]]
"""


def test_a_page_is_read_as_written() -> None:
    r = wb.parse("Cookbook:Jollof Rice II", PAGE)
    assert r is not None and r["name"] == "Jollof Rice"
    assert r["servings"] == "4\u20136"            # a range stays a range
    assert r["minutes"] == 90
    assert r["measured_lines"] == 3 and len(r["ingredients"]) == 4
    assert r["steps"][0] == "Heat the oil and fry the paste." and r["temperatures"] == ["180 °C"]
    assert r["conflicts"] == ["servings: 4\u20136 vs 6"]     # the two templates disagree: kept, not picked
    assert r["url"] == "https://en.wikibooks.org/wiki/Cookbook:Jollof_Rice_II" and "CC BY-SA" in r["licence"]
    assert wb.is_measured(r)                                  # 3 of 4 lines: 75%


def test_not_measured_and_not_a_recipe() -> None:
    r = wb.parse("Cookbook:Stew", "== Ingredients ==\n*Beef\n*Onions\n*Salt\n*1 carrot\n")
    assert r is not None and not wb.is_measured(r)
    assert wb.parse("Cookbook:Rice", "Rice is a grain. See [[Cookbook:Grain]].") is None


def test_times_and_servings_without_numbers() -> None:
    assert wb.minutes("1hr 30 minutes") == 90 and wb.minutes("45 min") == 45 and wb.minutes("overnight") is None
    assert wb.servings("Serves 2-3") == "Serves 2-3" and wb.servings("a crowd") is None


def test_prep_cook_and_step_times_as_written() -> None:
    w = wb.times_as_written({"time": "Prep: 30 min; Cook: 3.5–4 h; Total: 4–5 h"})
    assert w == {"total": "4–5 h", "prep": "30 min", "cook": "3.5–4 h"}
    assert wb.single_minutes(w["prep"]) == 30 and wb.single_minutes(w["cook"]) is None   # a range is not picked
    assert wb.times_as_written({"prep_time": "10 minutes", "cook_time": "30 minutes"})["total"] is None  # not summed
    assert wb.times_as_written({"time": "1 hour"}) == {"total": "1 hour", "prep": None, "cook": None}
    steps = wb.step_details(["Simmer for 20-25 minutes.", "Bake at 350F, then gas mark 4 for 1 hour.", "Serve."])
    assert steps[0] == {"times": ["20-25 minutes"], "temperatures": []}
    assert steps[1] == {"times": ["1 hour"], "temperatures": ["350F", "gas mark 4"]}
    assert steps[2] == {"times": [], "temperatures": []}
