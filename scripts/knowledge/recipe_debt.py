"""Recipe debt, phase 0 (recipe completion campaign, proposed 2026-12-02): for every atlas dish, does one of its
recipes have everything a cook needs? Audit only: no recipe is changed, added or marked.

    python scripts/knowledge/recipe_debt.py   # after recipe_dish_links.py; needs notebook 01's recipe tables

A dish is "recipe complete" when at least one recipe the app links to it (`recipe_dish_links.match_recipes`) has
all six: ingredients, measurements (amounts with units), steps, servings, a cooking time the source gives (not our
estimate) and a source link. The proposal's rule: only a recipe with a source, measurements and steps is saved as
complete; anything else is "recipe incomplete" and waits for enrichment.

Measurements: no source in our tables keeps usable amounts. Food.com's quantities are dropped on purpose (no units,
and their count often does not match the ingredients: `recipe_details.py`), and the other sources list ingredient
names only. So "missing measurements" is counted from the sources, and the audit says so instead of guessing.

Validation rules (med27-coder's recipe validation rules, 2026-12-02): each part is checked on its own, because
complete does not mean accurate. Prep time must be over 0 and under 48 hours, cook time 0 or more and under 72
hours, servings over 0 and at most MAX_SERVINGS; a value outside counts as missing and raises a flag. Each recipe
gets a level (0 no recipe, 1 ingredients, 2 + steps, 3 + servings, 4 + prep and cook time, 5 + measurements,
6 + a reviewed source) and a score, the share of the six parts it has (ingredients, measurements, steps, servings,
prep time, cook time). Only levels 5 and 6 count as complete. Not checked yet: that each ingredient maps to a known
ingredient, and contradictory quantities (no source keeps quantities).

Writes data/knowledge/quality/recipe_debt.json (per dish: the gaps of its best recipe) and docs/audits/recipe_debt.md.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT / "src"))

from quality_reports import save_md, table
from recipe_dish_links import match_recipes

KNOW = ROOT / "data" / "knowledge"
DATA = ROOT / "data" / "processed"
SPLITS = ("train", "val", "test")
MEASURED_SOURCES: set[str] = set()   # sources whose ingredient lines keep amounts with units: none today
GAPS = ["missing ingredients", "missing measurements", "missing steps", "missing servings", "missing prep time",
        "missing cook time", "missing source link"]
PARTS = ["missing ingredients", "missing measurements", "missing steps", "missing servings", "missing prep time",
         "missing cook time"]                       # the six parts of the score
FLAGS = ["duplicate ingredients", "servings out of range", "prep time out of range", "cook time out of range"]
MAX_SERVINGS = 50
MAX_PREP_MINUTES = 48 * 60
MAX_COOK_MINUTES = 72 * 60
REVIEWED_SOURCES: set[str] = set()   # recipe sources a person has reviewed (level 6): none yet, review item 44


def _names(v: object) -> list[str]:
    return [str(x).strip().lower() for x in v] if v is not None and not isinstance(v, (float, str)) else []


def recipe_gaps(df: pd.DataFrame) -> pd.DataFrame:
    """One row per recipe: a True column per gap in GAPS and per flag in FLAGS, then its level and score."""
    names = df.ingredient_list.map(_names)
    servings = pd.to_numeric(df.servings.fillna(df.servings_listed), errors="coerce")
    prep = pd.to_numeric(df.prep_minutes, errors="coerce")
    cook = pd.to_numeric(df.cook_minutes, errors="coerce")
    servings_bad = servings.notna() & ((servings <= 0) | (servings > MAX_SERVINGS))
    prep_bad = prep.notna() & ((prep <= 0) | (prep >= MAX_PREP_MINUTES))
    cook_bad = cook.notna() & ((cook < 0) | (cook >= MAX_COOK_MINUTES))
    out = pd.DataFrame({
        "missing ingredients": names.map(len) == 0,
        "missing measurements": ~df.source.isin(MEASURED_SOURCES),
        "missing steps": df.instructions.fillna("").astype(str).str.strip().str.len() < 40,
        "missing servings": servings.isna() | servings_bad,
        "missing prep time": prep.isna() | prep_bad,
        "missing cook time": cook.isna() | cook_bad,
        "missing source link": df.url.isna() | (df.url.astype(str).str.strip() == ""),
        "duplicate ingredients": names.map(lambda n: len(n) != len(set(n))),
        "servings out of range": servings_bad,
        "prep time out of range": prep_bad,
        "cook time out of range": cook_bad,
    }, index=df.index)
    out["level"] = [recipe_level(r, src) for r, src in zip(out.to_dict("records"), df.source, strict=True)]
    out["score"] = (100 * (1 - out[PARTS].mean(axis=1))).round(0).astype(int)
    return out


def recipe_level(gaps: dict, source: str) -> int:
    """0 no ingredients ... 6 fully checked with a reviewed source; each level needs all the ones below it."""
    steps = [("missing ingredients",), ("missing steps",), ("missing servings",),
             ("missing prep time", "missing cook time"), ("missing measurements",)]
    level = 0
    for need in steps:
        if any(gaps[g] for g in need):
            return level
        level += 1
    return 6 if source in REVIEWED_SOURCES and not gaps["missing source link"] else level


def main() -> None:
    dishes = {d["qid"]: d for d in (json.loads(line) for line in (KNOW / "dishes.jsonl").open(encoding="utf-8"))
              if d.get("kind") == "dish"}
    links = match_recipes()
    links = links[links.qid.isin(dishes)]
    cols = ["recipe_id", "source", "ingredient_list", "instructions", "servings", "minutes", "url"]
    recipes = pd.concat([pd.read_parquet(DATA / f"recipes_{s}.parquet", columns=cols) for s in SPLITS],
                        ignore_index=True)
    details = pd.read_parquet(DATA / "foodcom_details.parquet", columns=["recipe_id", "servings_listed",
                                                                        "prep_minutes", "cook_minutes"])
    recipes = recipes.merge(details, on="recipe_id", how="left")
    recipes = recipes[recipes.recipe_id.isin(set(links.recipe_id))].reset_index(drop=True)
    gaps = recipe_gaps(recipes)
    recipes["n_gaps"] = gaps[GAPS].sum(axis=1)
    recipes = pd.concat([recipes, gaps], axis=1).merge(links[["recipe_id", "qid"]], on="recipe_id")
    best = (recipes.sort_values(["qid", "level", "score", "n_gaps"], ascending=[True, False, False, True])
            .drop_duplicates("qid").set_index("qid"))
    per_level: Counter = Counter()
    per_flag: Counter = Counter()
    rows, per_gap, per_country = [], Counter(), Counter()
    for qid, d in dishes.items():
        country = d.get("country") or ""
        if qid not in best.index:
            row_gaps, level, score, flags = ["no recipe"], 0, 0, []
        else:
            row_gaps = [g for g in GAPS if bool(best.at[qid, g])]
            level, score = int(best.at[qid, "level"]), int(best.at[qid, "score"])
            flags = [f for f in FLAGS if bool(best.at[qid, f])]
        per_level[level] += 1
        per_flag.update(flags)
        per_gap.update(row_gaps)
        if row_gaps:
            per_country[country] += 1
        rows.append({"qid": qid, "dish": d["name"], "country": country,
                     "recipes": int((recipes.qid == qid).sum()), "level": level, "score": score,
                     "gaps": row_gaps, "flags": flags,
                     "status": "recipe complete" if level >= 5 else "recipe incomplete"})
    complete = sum(r["status"] == "recipe complete" for r in rows)
    with_recipe = sum(r["recipes"] > 0 for r in rows)
    without_measure_only = sum(r["gaps"] == ["missing measurements"] for r in rows)
    (KNOW / "quality" / "recipe_debt.json").write_text(json.dumps({
        "by": "scripts/knowledge/recipe_debt.py", "built_on": date.today().isoformat(),
        "rule": ("level 0 no recipe, 1 ingredients, 2 + steps, 3 + servings, 4 + prep and cook time, 5 + measurements, "
                 "6 + a reviewed source; complete = level 5 or 6; score = share of ingredients, measurements, steps, "
                 "servings, prep time and cook time (recipe validation rules, med27-coder, 2026-12-02)"),
        "dishes": len(rows), "with_a_recipe": with_recipe, "recipe_complete": complete,
        "per_level": {str(k): per_level[k] for k in range(7)}, "per_gap": dict(per_gap.most_common()),
        "per_flag": dict(per_flag.most_common()), "rows": rows}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8", newline="\n")
    by_source = recipes.groupby("source")[GAPS].mean().mul(100).round(0)
    lines = [f"# Recipe debt (recipe completion, phase 0, {date.today().isoformat()})", "",
             (f"For each of the {len(rows):,} atlas dishes: does one recipe the app links to it have ingredients, "
              "measurements, steps, servings, a cooking time from its source and a source link? From "
              "`scripts/knowledge/recipe_debt.py`. **Audit only:** nothing is changed or added."), "",
             (f"**{with_recipe:,}** dishes have at least one recipe; **{complete:,}** are recipe complete. "
              f"{without_measure_only:,} dishes lack only measurements."), "",
             ("**Why measurements are missing everywhere:** no source in our tables keeps usable amounts. Food.com's "
              "quantities are dropped on purpose (no units, and their count often does not match the ingredients), "
              "and CulinaryDB, the Hugging Face set and TheMealDB list ingredient names only in our tables. Completing "
              "recipes needs a source with amounts, steps and a link under a licence that allows showing them; "
              "nothing is written by a model."), "",
             ("**Levels** (recipe validation rules, 2026-12-02): 0 no recipe, 1 ingredients, 2 + steps, 3 + servings, "
              "4 + prep and cook time, 5 + measurements, 6 + a reviewed source. Only 5 and 6 are complete. A time or "
              f"serving outside the limits (prep under {MAX_PREP_MINUTES // 60} h, cook under "
              f"{MAX_COOK_MINUTES // 60} h, 1 to {MAX_SERVINGS} servings) counts as missing and is flagged. The score "
              "is the share of the six parts a dish's best recipe has. Not checked yet: that each ingredient maps to "
              "a known ingredient, and contradictory quantities."), "",
             "## Dishes by level (their best recipe)", ""]
    lines += table(["Level", "Dishes"], [[k, per_level[k]] for k in range(7)])
    lines += ["", "## Flags for review (their best recipe)", ""]
    lines += table(["Flag", "Dishes"], [[f, per_flag[f]] for f in FLAGS])
    lines += ["", "## Dishes by gap (their best recipe)", ""]
    lines += table(["Gap", "Dishes"], [[g, n] for g, n in per_gap.most_common()])
    lines += ["", "## Linked recipes by source: share with each gap (%)", ""]
    lines += table(["Source", "Recipes", *GAPS],
                   [[s, int((recipes.source == s).sum()), *[int(by_source.at[s, g]) for g in GAPS]]
                    for s in by_source.index])
    lines += ["", "## Countries with the most incomplete dishes", ""]
    lines += table(["Country", "Incomplete dishes"], [[c or "(no country)", n] for c, n in per_country.most_common(15)])
    save_md("recipe_debt.md", lines)
    print(f"{len(rows)} dishes; {with_recipe} with a recipe; {complete} complete; levels "
          f"{dict(sorted(per_level.items()))}; flags {dict(per_flag)}; gaps {dict(per_gap.most_common())}")


if __name__ == "__main__":
    main()
