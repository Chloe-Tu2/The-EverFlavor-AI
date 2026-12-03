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

Recipe debt in numbers (med27-coder's overnight charter, 2026-12-02): a dish's debt is how many of the seven
parts (the six above and a source link) its best recipe lacks; a dish with no recipe owes all seven. The total is
the sum over all dishes, so "debt removed" is one number between two runs. Also reported: the average score, the
score bands, recipes at 90% or more and under 50%, and the debt per country and per cuisine family.

Writes data/knowledge/quality/recipe_debt.json (per dish: the gaps of its best recipe) and docs/audits/recipe_debt.md.
"""
from __future__ import annotations

import json
import re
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
from wikibooks_cookbook import minutes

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
WEIGHTS = {"missing ingredients": 20, "missing measurements": 20, "missing steps": 20, "missing servings": 10,
           "missing prep time": 10, "missing cook time": 10, "missing source link": 10}   # foundation-first brief
BANDS = [(90, 100, "Complete (90-100)"), (70, 89, "Strong (70-89)"), (50, 69, "Partial (50-69)"),
         (30, 49, "Weak (30-49)"), (0, 29, "Stub (0-29)")]
WIKIBOOKS = KNOW / "wikibooks_recipes.jsonl"   # wikibooks_cookbook.py: adopted under review item 44


def dish_debt(gaps: list[str]) -> int:
    """How many of the seven parts (GAPS) a dish's best recipe lacks; a dish with no recipe owes all seven."""
    return len(GAPS) if gaps == ["no recipe"] else len(gaps)


def summary(rows: list[dict], scores: pd.Series) -> dict:
    """The run's numbers: total debt, average score of the dishes with a recipe and of every linked recipe, the
    score bands, and how many dishes are at 90% or more and under 50%."""
    dish_scores = pd.Series([r["score"] for r in rows if r["recipes"]], dtype=float)
    return {"total_debt": sum(r["debt"] for r in rows), "debt_if_nothing": len(rows) * len(GAPS),
            "average_dish_score": round(float(dish_scores.mean()), 1) if len(dish_scores) else 0.0,
            "average_recipe_score": round(float(scores.mean()), 1) if len(scores) else 0.0,
            "recipes_scored": len(scores),
            "bands": {name: int(dish_scores.between(lo, hi).sum()) for lo, hi, name in BANDS},
            "at_least_90": int((dish_scores >= 90).sum()), "under_50": int((dish_scores < 50).sum())}


def debt_by(rows: list[dict], key: str) -> list[dict]:
    """Debt per country or cuisine family, the largest first."""
    out: dict[str, dict] = {}
    for r in rows:
        g = out.setdefault(r[key] or "", {key: r[key] or "", "dishes": 0, "with_a_recipe": 0, "debt": 0, "scores": []})
        g["dishes"] += 1
        g["debt"] += r["debt"]
        if r["recipes"]:
            g["with_a_recipe"] += 1
            g["scores"].append(r["score"])
    for g in out.values():
        scores = g.pop("scores")
        g["average_score"] = round(sum(scores) / len(scores), 1) if scores else 0.0
    return sorted(out.values(), key=lambda g: (-g["debt"], g[key]))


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
    measured = df["measured"].fillna(False).astype(bool) if "measured" in df else pd.Series(False, index=df.index)
    # Review item 44 (med27-coder, 2026-12-03): a total time the source gives counts for prep and cook when the
    # source does not split it; the split is never worked out
    minutes = pd.to_numeric(df["minutes"], errors="coerce") if "minutes" in df else pd.Series(float("nan"), index=df.index)
    total = minutes.between(1, MAX_PREP_MINUTES + MAX_COOK_MINUTES) & prep.isna() & cook.isna()
    out = pd.DataFrame({
        "missing ingredients": names.map(len) == 0,
        "missing measurements": ~(df.source.isin(MEASURED_SOURCES) | measured),
        "missing steps": df.instructions.fillna("").astype(str).str.strip().str.len() < 40,
        "missing servings": servings.isna() | servings_bad,
        "missing prep time": (prep.isna() & ~total) | prep_bad,
        "missing cook time": (cook.isna() & ~total) | cook_bad,
        "missing source link": df.url.isna() | (df.url.astype(str).str.strip() == ""),
        "duplicate ingredients": names.map(lambda n: len(n) != len(set(n))),
        "servings out of range": servings_bad,
        "prep time out of range": prep_bad,
        "cook time out of range": cook_bad,
    }, index=df.index)
    out["level"] = [recipe_level(r, src) for r, src in zip(out.to_dict("records"), df.source, strict=True)]
    out["score"] = (100 - sum(out[g].astype(int) * w for g, w in WEIGHTS.items())).astype(int)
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


def wikibooks_rows() -> pd.DataFrame:
    """The adopted Wikibooks recipes (review item 44) as rows like ours, one per page and atlas dish. Servings and
    times stay as written in the recipe file; here a range is checked against the limits by the number it starts
    with (servings) or the one the page states last (times), only to see that it is a real value."""
    if not WIKIBOOKS.exists():
        return pd.DataFrame()
    rows = []
    with WIKIBOOKS.open(encoding="utf-8") as f:
        for r in map(json.loads, f):
            serves = re.search(r"\d+", r["servings"] or "")
            written = r["time_written"]
            for qid in r["qids"]:
                rows.append({"recipe_id": "wikibooks:" + r["title"], "qid": qid, "source": "wikibooks",
                             "recipe_name": r["name"], "cuisine_family": None, "ingredient_list": r["ingredients"],
                             "instructions": " ".join(r["steps"]),
                             "servings": float(serves.group()) if serves else None, "servings_listed": None,
                             "minutes": minutes(written["total"]) if written["total"] else None,
                             "prep_minutes": minutes(written["prep"]) if written["prep"] else None,
                             "cook_minutes": minutes(written["cook"]) if written["cook"] else None,
                             "url": r["url"], "measured": r["measured"]})
    return pd.DataFrame(rows)


def main() -> None:
    dishes = {d["qid"]: d for d in (json.loads(line) for line in (KNOW / "dishes.jsonl").open(encoding="utf-8"))
              if d.get("kind") == "dish"}
    links = match_recipes()
    links = links[links.qid.isin(dishes)]
    cols = ["recipe_id", "source", "recipe_name", "cuisine_family", "ingredient_list", "instructions", "servings", "minutes", "url"]
    recipes = pd.concat([pd.read_parquet(DATA / f"recipes_{s}.parquet", columns=cols) for s in SPLITS],
                        ignore_index=True)
    details = pd.read_parquet(DATA / "foodcom_details.parquet", columns=["recipe_id", "servings_listed",
                                                                        "prep_minutes", "cook_minutes"])
    recipes = recipes.merge(details, on="recipe_id", how="left")
    recipes = recipes[recipes.recipe_id.isin(set(links.recipe_id))].reset_index(drop=True)
    wb = wikibooks_rows()
    if not wb.empty:
        wb = wb[wb.qid.isin(dishes)]
        links = pd.concat([links[["recipe_id", "qid"]], wb[["recipe_id", "qid"]]], ignore_index=True)
        recipes = pd.concat([recipes, wb.drop(columns="qid").drop_duplicates("recipe_id")], ignore_index=True)
    gaps = recipe_gaps(recipes)
    recipes["n_gaps"] = gaps[GAPS].sum(axis=1)
    recipes = pd.concat([recipes, gaps], axis=1).merge(links[["recipe_id", "qid"]], on="recipe_id")
    best = (recipes.sort_values(["qid", "level", "score", "n_gaps"], ascending=[True, False, False, True])
            .drop_duplicates("qid").set_index("qid"))
    per_level: Counter = Counter()
    per_flag: Counter = Counter()
    rows, per_gap = [], Counter()
    for qid, d in dishes.items():
        country = d.get("country") or ""
        if qid not in best.index:
            row_gaps, level, score, flags, cuisine, best_name = ["no recipe"], 0, 0, [], "", ""
        else:
            row_gaps = [g for g in GAPS if bool(best.at[qid, g])]
            level, score = int(best.at[qid, "level"]), int(best.at[qid, "score"])
            flags = [f for f in FLAGS if bool(best.at[qid, f])]
            cuisine = str(best.at[qid, "cuisine_family"] or "") if pd.notna(best.at[qid, "cuisine_family"]) else ""
            best_name, source = str(best.at[qid, "recipe_name"]), str(best.at[qid, "source"])
        per_level[level] += 1
        per_flag.update(flags)
        per_gap.update(row_gaps)
        rows.append({"qid": qid, "dish": d["name"], "country": country, "cuisine_family": cuisine,
                     "best_recipe": best_name, "best_source": source if best_name else "",
                     "recipes": int((recipes.qid == qid).sum()), "level": level, "score": score,
                     "debt": dish_debt(row_gaps),
                     "gaps": row_gaps, "flags": flags,
                     "status": "recipe complete" if level >= 5 else "recipe incomplete"})
    numbers = summary(rows, recipes.drop_duplicates("recipe_id")["score"])
    by_country, by_cuisine = debt_by(rows, "country"), debt_by([r for r in rows if r["recipes"]], "cuisine_family")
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
        "per_flag": dict(per_flag.most_common()), "summary": numbers, "by_country": by_country,
        "by_cuisine_family": by_cuisine, "rows": rows}, ensure_ascii=False, indent=1) + "\n",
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
             "## Recipe debt in numbers", "",
             (f"**Total recipe debt: {numbers['total_debt']:,}** missing parts of {numbers['debt_if_nothing']:,} "
              f"(seven parts per dish; a dish with no recipe owes all seven). Average score of the dishes with a "
              f"recipe: **{numbers['average_dish_score']}%**; of all {numbers['recipes_scored']:,} linked recipes: "
              f"{numbers['average_recipe_score']}%. Dishes at 90% or more: {numbers['at_least_90']:,}; under 50%: "
              f"{numbers['under_50']:,}."), ""]
    lines += table(["Score band (dishes with a recipe)", "Dishes"], [[k, v] for k, v in numbers["bands"].items()])
    lines += ["", "## Dishes by level (their best recipe)", ""]
    lines += table(["Level", "Dishes"], [[k, per_level[k]] for k in range(7)])
    lines += ["", "## Flags for review (their best recipe)", ""]
    lines += table(["Flag", "Dishes"], [[f, per_flag[f]] for f in FLAGS])
    lines += ["", "## Dishes by gap (their best recipe)", ""]
    lines += table(["Gap", "Dishes"], [[g, n] for g, n in per_gap.most_common()])
    lines += ["", "## Linked recipes by source: share with each gap (%)", ""]
    lines += table(["Source", "Recipes", *GAPS],
                   [[s, int((recipes.source == s).sum()), *[int(by_source.at[s, g]) for g in GAPS]]
                    for s in by_source.index])
    lines += ["", "## Countries with the largest recipe debt", ""]
    lines += table(["Country", "Dishes", "With a recipe", "Average score", "Debt"],
                   [[g["country"] or "(no country)", g["dishes"], g["with_a_recipe"], g["average_score"], g["debt"]]
                    for g in by_country[:20]])
    lines += ["", "## Cuisine families by recipe debt (dishes with a recipe)", ""]
    lines += table(["Cuisine family", "Dishes", "Average score", "Debt"],
                   [[g["cuisine_family"] or "(none)", g["dishes"], g["average_score"], g["debt"]]
                    for g in by_cuisine[:20]])
    lines += ["", "## The most complete dishes (best recipe)", ""]
    top = sorted((r for r in rows if r["recipes"]), key=lambda r: (-r["score"], -r["level"], r["dish"]))[:10]
    lines += table(["Dish", "Country", "Best recipe", "Source", "Level", "Score"],
                   [[r["dish"], r["country"], r["best_recipe"], r["best_source"], r["level"], r["score"]] for r in top])
    save_md("recipe_debt.md", lines)
    print(f"debt {numbers['total_debt']} of {numbers['debt_if_nothing']}; avg dish score {numbers['average_dish_score']}; "
          f"bands {numbers['bands']}")
    print(f"{len(rows)} dishes; {with_recipe} with a recipe; {complete} complete; levels "
          f"{dict(sorted(per_level.items()))}; flags {dict(per_flag)}; gaps {dict(per_gap.most_common())}")


if __name__ == "__main__":
    main()
