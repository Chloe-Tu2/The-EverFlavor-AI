"""Recipe provenance and stated temperatures (recipe accuracy charter, 2026-12-02). Audit only: no recipe changes.

    python scripts/knowledge/recipe_provenance.py   # needs notebook 01's recipe tables

Provenance: every recipe must be traceable to a source, its link, licence, date retrieved, review status and
evidence tier. The per-source facts live in data/reference/recipe_sources.csv (the licence and version as written in
docs/sources.md; tiers A to D from the overnight brief: A edited and freely licensed, B open dataset with a free
licence and a link per recipe, C licence "see the dataset page", D non-commercial, unlicensed or model-written). A
recipe whose source is not in that table is counted as "provenance missing"; one without its own link is counted
too. Nothing is dropped.

Temperatures: an oven, frying or doneness temperature as the recipe's own steps state it ("350 degrees",
"180 C", "preheat oven to 375", "gas mark 4"); none is ever added. For recipes with meat, poultry, fish or eggs it also counts how many
state a doneness temperature or a thermometer, the safety step a cook most needs.

Writes data/knowledge/quality/recipe_provenance.json and docs/audits/recipe_provenance.md.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))

from quality_reports import save_md, table

DATA = ROOT / "data" / "processed"
KNOW = ROOT / "data" / "knowledge"
SOURCES = ROOT / "data" / "reference" / "recipe_sources.csv"
SPLITS = ("train", "val", "test")
TEMPERATURE = re.compile(r"\b(\d{2,3})\s*(?:\u00b0\s*|degrees?\s*|deg\.?\s*)(?:f\b|c\b|fahrenheit|celsius)?|"
                         r"\b(\d{3})\s*(?:f|c)\b|\boven (?:to|at)\s*\d{3}\b|\bgas mark\s*\d", re.IGNORECASE)
DONENESS = re.compile(r"\binternal temp|\bthermometer\b|\bmeat thermometer|\breaches?\s+\d{3}\b", re.IGNORECASE)
ANIMAL = ["contains_meat", "contains_poultry", "contains_fish", "contains_egg"]


def states_temperature(text: object) -> bool:
    """True when the steps state a temperature (a number with degrees, F or C, or a gas mark)."""
    return isinstance(text, str) and bool(TEMPERATURE.search(text))


def states_doneness(text: object) -> bool:
    """True when the steps give an internal (doneness) temperature or call for a thermometer."""
    return isinstance(text, str) and bool(DONENESS.search(text))


def has_link(url: pd.Series) -> pd.Series:
    return url.notna() & url.astype(str).str.startswith("http")


def main() -> None:
    with SOURCES.open(encoding="utf-8") as f:
        sources = {r["source"]: r for r in csv.DictReader(f)}
    cols = ["recipe_id", "source", "url", "instructions", *ANIMAL]
    t = pd.concat([pd.read_parquet(DATA / f"recipes_{s}.parquet", columns=cols) for s in SPLITS], ignore_index=True)
    t["known"] = t.source.isin(sources)
    t["link"] = has_link(t.url)
    t["temp"] = t.instructions.map(states_temperature)
    t["animal"] = t[ANIMAL].fillna(False).astype(bool).any(axis=1)
    t["doneness"] = t.instructions.map(states_doneness)
    per = []
    for src, g in t.groupby("source"):
        meta = sources.get(str(src), {})
        animal = g[g.animal]
        per.append({"source": src, "name": meta.get("name", ""), "licence": meta.get("licence", "provenance missing"),
                    "tier": meta.get("evidence_tier", ""), "review_status": meta.get("review_status", ""),
                    "recipes": len(g), "with_link": int(g.link.sum()), "with_temperature": int(g.temp.sum()),
                    "animal_recipes": len(animal), "animal_with_doneness": int(animal.doneness.sum())})
    numbers = {"recipes": len(t), "provenance_missing": int((~t.known).sum()), "without_own_link": int((~t.link).sum()),
               "with_temperature": int(t.temp.sum()), "animal_recipes": int(t.animal.sum()),
               "animal_with_doneness": int((t.animal & t.doneness).sum()),
               "by_tier": {k: int(v) for k, v in t.source.map(lambda s: sources.get(s, {}).get("evidence_tier", "none"))
                           .value_counts().sort_index().items()}}
    (KNOW / "quality" / "recipe_provenance.json").write_text(json.dumps(
        {"by": "scripts/knowledge/recipe_provenance.py", "built_on": date.today().isoformat(), "numbers": numbers,
         "sources": per}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    n = numbers
    lines = [f"# Recipe provenance and stated temperatures ({date.today().isoformat()})", "",
             (f"All {n['recipes']:,} recipes in our tables, from `scripts/knowledge/recipe_provenance.py`. Per-source "
              "facts (licence, version, tier) are in `data/reference/recipe_sources.csv`, as written in "
              "[sources.md](../sources.md). **Audit only:** no recipe is changed, dropped or given a value."), "",
             "## Provenance", "",
             (f"Provenance missing (source not in the table): **{n['provenance_missing']:,}**. Recipes without their "
              f"own link: **{n['without_own_link']:,}** ({100 * n['without_own_link'] / n['recipes']:.1f}%). By "
              "evidence tier: " + ", ".join(f"{k} {v:,}" for k, v in n["by_tier"].items()) + ". No source is tier A "
              "or B yet, so no recipe can reach level 6; the candidate for both is the Wikibooks Cookbook (review "
              "item 44)."), ""]
    lines += table(["Source", "Licence", "Tier", "Recipes", "With own link", "Review"],
                   [[p["source"], p["licence"], p["tier"], p["recipes"], p["with_link"], p["review_status"]] for p in per])
    lines += ["", "## Temperatures the steps state", "",
              (f"{n['with_temperature']:,} recipes state an oven, frying or other temperature in their steps. Of the "
               f"{n['animal_recipes']:,} recipes with meat, poultry, fish or eggs, **{n['animal_with_doneness']:,}** "
               "give a doneness temperature or call for a thermometer. A safe minimum internal temperature would come "
               "from USDA FSIS's chart as a separate food safety note, never written into a recipe's steps."), ""]
    lines += table(["Source", "Recipes", "State a temperature", "Meat, poultry, fish or eggs", "With doneness"],
                   [[p["source"], p["recipes"], p["with_temperature"], p["animal_recipes"], p["animal_with_doneness"]]
                    for p in per])
    save_md("recipe_provenance.md", lines)
    print(json.dumps(numbers))


if __name__ == "__main__":
    main()
