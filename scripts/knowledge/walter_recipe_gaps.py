"""Walter's recipe knowledge (recipe accuracy charter, 2026-12-02): for each atlas dish, can Walter answer the cook's
questions from sourced data only? Audit only: nothing is written into the knowledge, and no answer is made up.

    python scripts/knowledge/walter_recipe_gaps.py   # after recipe_debt.py, walter_gaps.py and wikibooks_cookbook.py

The questions, and the sourced field that answers each:
- What ingredients are required: the dish's best linked recipe has an ingredient list (recipe_debt.json).
- How much of each: that recipe has measurements (amounts with units). None does today: no source we use keeps them.
- How many servings: that recipe lists its servings, within the validation limits.
- How long does it take: that recipe gives a prep or a cook time from its source (not our estimate).
- What variations exist: Walter's "its versions" (Wikidata variants or the article's own Variations section).
- What dishes are similar: a next dish along the Food Graph (Walter's "similar dishes").
- Which region traditionally cooks it: a country and Wikidata's origin or a culinary region ("where is it from").

A dish with a measured Wikibooks recipe of the same name (wikibooks_cookbook.json) is marked: it could answer more
if the team adopts that source (review item 44). Writes docs/audits/walter_recipe_gap_report.md and
data/knowledge/quality/walter_recipe_gaps.json.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))

from quality_reports import read, save_md, table
from walter_gaps import answers

KNOW = ROOT / "data" / "knowledge"
QUESTIONS = ["ingredients", "how much of each", "servings", "how long", "variations", "similar dishes",
             "region that cooks it"]
RECIPE_QUESTIONS = QUESTIONS[:4]


def recipe_answers(row: dict) -> dict[str, bool]:
    """The four recipe questions from a recipe_debt.json row (its best recipe's gaps)."""
    has = row["recipes"] > 0
    gaps = set(row["gaps"])
    return {"ingredients": has and "missing ingredients" not in gaps,
            "how much of each": has and "missing measurements" not in gaps,
            "servings": has and "missing servings" not in gaps,
            "how long": has and not {"missing prep time", "missing cook time"} <= gaps}


def main() -> None:
    debt = {r["qid"]: r for r in read(KNOW / "quality" / "recipe_debt.json")["rows"]}
    walter = read(KNOW / "walter_context.json")["dishes"]
    paths = read(KNOW / "discovery_paths.json")["dishes"]
    versions_file = KNOW / "dish_versions.json"
    versions = read(versions_file)["dishes"] if versions_file.exists() else {}
    wb_file = KNOW / "quality" / "wikibooks_cookbook.json"
    wikibooks = {c["qid"] for c in read(wb_file)["candidates"]} if wb_file.exists() else set()
    dishes = [json.loads(line) for line in (KNOW / "dishes.jsonl").open(encoding="utf-8")]
    rows = []
    for d in (d for d in dishes if d.get("kind") == "dish" and d["qid"] in debt):
        five = answers(d, walter, paths, versions)
        got = {**recipe_answers(debt[d["qid"]]), "variations": five["its versions"],
               "similar dishes": five["similar dishes"], "region that cooks it": five["where is it from"]}
        rows.append({"qid": d["qid"], "dish": d["name"], "country": d.get("country") or "",
                     "recipes": debt[d["qid"]]["recipes"], "answered": sum(got.values()),
                     "missing": [q for q in QUESTIONS if not got[q]], "wikibooks_candidate": d["qid"] in wikibooks})
    n = len(rows)
    per_q = {q: n - sum(q in r["missing"] for r in rows) for q in QUESTIONS}
    spread = Counter(r["answered"] for r in rows)
    by_country: dict[str, list[int]] = defaultdict(list)
    for r in rows:
        by_country[r["country"]].append(r["answered"])
    countries = sorted(((c, len(v), sum(v) / len(v)) for c, v in by_country.items() if c and len(v) >= 5),
                       key=lambda x: (x[2], x[0]))
    queue = sorted((r for r in rows if r["missing"]), key=lambda r: (-r["recipes"], len(r["missing"]), r["dish"]))
    (KNOW / "quality" / "walter_recipe_gaps.json").write_text(json.dumps(
        {"by": "scripts/knowledge/walter_recipe_gaps.py", "built_on": date.today().isoformat(), "questions": QUESTIONS,
         "answered_per_question": per_q, "dishes": queue}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8", newline="\n")
    lines = [f"# Walter's recipe knowledge: gaps ({date.today().isoformat()})", "",
             (f"For each of the {n:,} atlas dishes: can Walter answer the cook's seven questions from sourced data "
              "only? From `scripts/knowledge/walter_recipe_gaps.py` (the recipe accuracy charter, 2026-12-02). "
              "**Audit only:** no answer is written by a model; a missing answer waits for a source."), "",
             "## Dishes Walter can answer, per question", ""]
    lines += table(["Question", "Dishes", "Share"], [[q, per_q[q], f"{100 * per_q[q] / n:.1f}%"] for q in QUESTIONS])
    lines += ["", ("**How much of each** is 0 for every dish: no recipe source we use keeps amounts with units. "
                   f"{len(wikibooks):,} dishes have a measured Wikibooks recipe with steps and servings that could "
                   "answer it if the team adopts that source ([wikibooks_cookbook.md](wikibooks_cookbook.md), review "
                   "item 44)."), "", "## How many of the seven each dish answers", ""]
    lines += table(["Questions answered", "Dishes"], [[k, spread[k]] for k in range(len(QUESTIONS), -1, -1)])
    lines += ["", "## Countries where Walter knows least about cooking (5 dishes or more)", ""]
    lines += table(["Country", "Dishes", "Average answered (of 7)"], [[c, k, f"{a:.2f}"] for c, k, a in countries[:20]])
    lines += ["", "## First to fill: the dishes with the most recipes and a missing answer", "",
              "The full queue: `data/knowledge/quality/walter_recipe_gaps.json`.", ""]
    lines += table(["Dish", "Country", "Recipes", "Missing", "Wikibooks candidate"],
                   [[r["dish"], r["country"], r["recipes"], ", ".join(r["missing"]),
                     "yes" if r["wikibooks_candidate"] else ""] for r in queue[:30]])
    save_md("walter_recipe_gap_report.md", lines)
    print(f"{n} dishes; per question {per_q}; spread {dict(sorted(spread.items()))}")


if __name__ == "__main__":
    main()
