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
GAPS = ["missing ingredients", "missing measurements", "missing steps", "missing servings", "missing times",
        "missing source link"]


def recipe_gaps(df: pd.DataFrame) -> pd.DataFrame:
    """One row per recipe, a True column per gap in GAPS."""
    n_ing = df.ingredient_list.map(lambda v: len(v) if v is not None and not isinstance(v, float) else 0)
    servings = df.servings.fillna(df.servings_listed)
    minutes = df.minutes.fillna(df.total_minutes)
    return pd.DataFrame({
        "missing ingredients": n_ing == 0,
        "missing measurements": ~df.source.isin(MEASURED_SOURCES),
        "missing steps": df.instructions.fillna("").astype(str).str.strip().str.len() < 40,
        "missing servings": servings.isna() | (servings <= 0),
        "missing times": minutes.isna(),
        "missing source link": df.url.isna() | (df.url.astype(str).str.strip() == ""),
    }, index=df.index)


def main() -> None:
    dishes = {d["qid"]: d for d in (json.loads(line) for line in (KNOW / "dishes.jsonl").open(encoding="utf-8"))
              if d.get("kind") == "dish"}
    links = match_recipes()
    links = links[links.qid.isin(dishes)]
    cols = ["recipe_id", "source", "ingredient_list", "instructions", "servings", "minutes", "url"]
    recipes = pd.concat([pd.read_parquet(DATA / f"recipes_{s}.parquet", columns=cols) for s in SPLITS],
                        ignore_index=True)
    details = pd.read_parquet(DATA / "foodcom_details.parquet", columns=["recipe_id", "servings_listed",
                                                                        "total_minutes"])
    recipes = recipes.merge(details, on="recipe_id", how="left")
    recipes = recipes[recipes.recipe_id.isin(set(links.recipe_id))].reset_index(drop=True)
    gaps = recipe_gaps(recipes)
    recipes["n_gaps"] = gaps.sum(axis=1)
    recipes = pd.concat([recipes, gaps], axis=1).merge(links[["recipe_id", "qid"]], on="recipe_id")
    best = recipes.sort_values(["qid", "n_gaps"]).drop_duplicates("qid").set_index("qid")
    rows, per_gap, per_country = [], Counter(), Counter()
    for qid, d in dishes.items():
        country = d.get("country") or ""
        if qid not in best.index:
            row_gaps = ["no recipe"]
        else:
            row_gaps = [g for g in GAPS if bool(best.at[qid, g])]
        per_gap.update(row_gaps)
        if row_gaps:
            per_country[country] += 1
        rows.append({"qid": qid, "dish": d["name"], "country": country,
                     "recipes": int((recipes.qid == qid).sum()), "gaps": row_gaps,
                     "status": "recipe complete" if not row_gaps else "recipe incomplete"})
    complete = sum(r["status"] == "recipe complete" for r in rows)
    with_recipe = sum(r["recipes"] > 0 for r in rows)
    without_measure_only = sum(r["gaps"] == ["missing measurements"] for r in rows)
    (KNOW / "quality" / "recipe_debt.json").write_text(json.dumps({
        "by": "scripts/knowledge/recipe_debt.py", "built_on": date.today().isoformat(),
        "rule": ("recipe complete: one linked recipe has ingredients, measurements, steps, servings, a source time "
                 "and a source link (recipe completion campaign, proposed 2026-12-02)"),
        "dishes": len(rows), "with_a_recipe": with_recipe, "recipe_complete": complete,
        "per_gap": dict(per_gap.most_common()), "rows": rows}, ensure_ascii=False, indent=1) + "\n",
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
             "## Dishes by gap (their best recipe)", ""]
    lines += table(["Gap", "Dishes"], [[g, n] for g, n in per_gap.most_common()])
    lines += ["", "## Linked recipes by source: share with each gap (%)", ""]
    lines += table(["Source", "Recipes", *GAPS],
                   [[s, int((recipes.source == s).sum()), *[int(by_source.at[s, g]) for g in GAPS]]
                    for s in by_source.index])
    lines += ["", "## Countries with the most incomplete dishes", ""]
    lines += table(["Country", "Incomplete dishes"], [[c or "(no country)", n] for c, n in per_country.most_common(15)])
    save_md("recipe_debt.md", lines)
    print(f"{len(rows)} dishes; {with_recipe} with a recipe; {complete} complete; gaps {dict(per_gap.most_common())}")


if __name__ == "__main__":
    main()
