"""USDA MyPlate Kitchen recipes (public domain) from the Internet Archive's copies, for the live site (2026-12-03).

MyPlate Kitchen (myplate.gov) was retired by USDA in January 2026. Its recipes are U.S. government works (17 U.S.C.
105), read once and slowly from the Internet Archive, under the one exception to the no-scraping rule that
med27-coder made on 2026-12-03 (docs/governance/public_data_policy.md). Credit: USDA MyPlate Kitchen.

Only what each page states is kept, nothing is guessed: the name, the ingredient lines as written, the servings,
the prep and cook times when given, USDA's nutrition per serving, the page's own "Source" credit, and the link to
the archived page. Many recipes say they were adapted from another body (a state extension program, for example),
so the written directions are kept only when that credit names a U.S. federal agency or there is none; otherwise
the recipe is facts only, like the other imported collections. Photos are left out. No cuisine or country is
given by the page, so none is set.

1. Fetch the pages into `data/raw/myplate/pages/` (git-ignored; one `<slug>.html` per recipe).
2. Run from the project folder: `python scripts/knowledge/myplate_recipes.py`. It writes
   `data/knowledge/myplate_recipes.parquet`, which `scripts/demo_recipes.py` adds to the live site's data.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
PAGES = ROOT / "data" / "raw" / "myplate" / "pages"
OUT = ROOT / "data" / "knowledge" / "myplate_recipes.parquet"
SOURCE = "myplate"
ARCHIVE = "https://web.archive.org/web/2025/https://www.myplate.gov/recipes/"
# A credit naming one of these is a U.S. federal body, so its directions are public domain too
FEDERAL = re.compile(r"\b(?:USDA|U\.S\. Department|United States Department|Food and Nutrition Service|SNAP-Ed Connection|"
                     r"National Institutes? of Health|NIH|National Heart|National Cancer Institute|CDC|"
                     r"Centers for Disease Control|Team Nutrition|What's Cooking|MyPlate)\b", re.IGNORECASE)
NUMBER = re.compile(r"[\d.]+")


def text(fragment: str) -> str:
    """Plain text of an HTML fragment: tags out, entities decoded, spaces squeezed."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def detail(page: str, label: str) -> str | None:
    """The value next to an overview label such as 'Makes:' or 'Prep Time:'."""
    match = re.search(rf'detail--label[^>]*>\s*{label}\s*</span>\s*<span[^>]*detail--data[^>]*>(.*?)</span>', page, re.DOTALL)
    return text(match.group(1)) if match else None


def minutes(value: str | None) -> float | None:
    """Minutes in '1 hour 20 minutes', '45 minutes' or '1 1/2 hours'; None when the page gives none."""
    if not value:
        return None
    total, found = 0.0, False
    for amount, unit in re.findall(r"(\d+(?:\s+\d/\d)?|\d/\d)\s*(hours?|hrs?|minutes?|mins?)", value, re.IGNORECASE):
        parts = amount.split()
        number = sum(float(p.split("/")[0]) / float(p.split("/")[1]) if "/" in p else float(p) for p in parts)
        total += number * (60 if unit.lower().startswith("h") else 1)
        found = True
    return total if found else None


def nutrient(nutrition: dict, key: str) -> float | None:
    """A number from the page's schema.org nutrition block ('148.66 kcal' -> 148.66)."""
    match = NUMBER.search(str(nutrition.get(key) or ""))
    return float(match.group()) if match else None


def parse(slug: str, page: str) -> dict | None:
    """One recipe from its page; None when the page has no recipe in it."""
    block = re.search(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', page, re.DOTALL)
    recipe = {}
    if block:
        graph = json.loads(block.group(1)).get("@graph", [])
        recipe = next((g for g in graph if g.get("@type") == "Recipe"), {})
    ingredients_html = re.search(r'field--name-field-mp-ingredients.*?<ul[^>]*>(.*?)</ul>', page, re.DOTALL)
    lines = [text(li) for li in re.findall(r"<li[^>]*>(.*?)</li>", ingredients_html.group(1), re.DOTALL)] \
        if ingredients_html else []
    name = recipe.get("name") or None
    if not name or len(lines) < 2:
        return None
    steps_html = re.search(r'field--name-field-instructions.*?<div class="field__item">(.*?)</div>', page, re.DOTALL)
    steps = [text(li) for li in re.findall(r"<li[^>]*>(.*?)</li>", steps_html.group(1), re.DOTALL)] if steps_html else []
    credit_html = re.search(r'field--name-field-source.*?<span class="field__item">(.*?)</span>\s*</span>', page, re.DOTALL)
    credit = text(credit_html.group(1)) if credit_html else ""
    servings = NUMBER.search(detail(page, "Makes:") or "")
    nutrition = recipe.get("nutrition") or {}
    federal = not credit or bool(FEDERAL.search(credit))
    return {"slug": slug, "recipe_name": html.unescape(name), "ingredient_lines": lines,
            "instructions": "\n".join(steps) if federal and steps else None,
            "servings": float(servings.group()) if servings else None,
            "prep_minutes": minutes(detail(page, "Prep Time:")), "cook_minutes": minutes(detail(page, "Cook Time:")),
            "calories_per_serving": nutrient(nutrition, "calories"), "protein_g": nutrient(nutrition, "proteinContent"),
            "fat_g": nutrient(nutrition, "fatContent"), "carbs_g": nutrient(nutrition, "carbohydrateContent"),
            "sodium_mg": nutrient(nutrition, "sodiumContent"), "serving_size": nutrition.get("servingSize"),
            "source_credit": credit or "USDA MyPlate Kitchen"}


def split_for(slug: str) -> str:
    """A fixed split for each recipe from its slug (about 80/10/10)."""
    bucket = sum(map(ord, slug)) % 10
    return "test" if bucket == 0 else "val" if bucket == 1 else "train"


def build(records: list[dict]) -> pd.DataFrame:
    """The recipes with notebook 01's columns and flags, plus USDA's nutrition and the facts above."""
    from everflavor.diets import add_diet_profiles
    from everflavor.pipeline import (
        combine_sources,
        remove_excluded_recipes,
        run_pipeline,
    )
    rows = pd.DataFrame({"recipe_id": [r["slug"] for r in records], "recipe_name": [r["recipe_name"] for r in records],
                         "ingredients": [json.dumps(r["ingredient_lines"]) for r in records], "cuisine": ""})
    table = run_pipeline(rows, source="culinarydb")   # the recipe-list path: flags from the written lines
    by_slug = {r["slug"]: r for r in records}
    slugs = table["recipe_id"].str.removeprefix("culinarydb_")
    for column in ("instructions", "servings", "prep_minutes", "cook_minutes", "calories_per_serving", "protein_g",
                   "fat_g", "carbs_g", "sodium_mg", "serving_size", "source_credit"):
        table[column] = [by_slug[s][column] for s in slugs]
    table["minutes"] = table[["prep_minutes", "cook_minutes"]].sum(axis=1, min_count=1)
    table["ingredient_lines"] = [json.dumps(by_slug[s]["ingredient_lines"]) for s in slugs]
    table["url"] = ARCHIVE + slugs
    table["recipe_id"] = SOURCE + "_" + slugs
    table["source"] = SOURCE
    table["split"] = [split_for(s) for s in slugs]
    table, _, _ = combine_sources([table])   # vegan only if vegetarian, nutrition_plausible, at least 2 ingredients
    table, _ = remove_excluded_recipes(table)
    table = add_diet_profiles(table)
    return table.drop(columns=["flag_ingredients", "hf_health_labels"])


def main() -> None:
    records, empty = [], 0
    for path in sorted(PAGES.glob("*.html")):
        record = parse(path.stem, path.read_text(encoding="utf-8", errors="replace"))
        if record:
            records.append(record)
        else:
            empty += 1
    table = build(records)
    table.to_parquet(OUT, index=False)
    print(f"{OUT.name}: {len(table):,} recipes ({empty} pages without a recipe), "
          f"{int(table['instructions'].notna().sum()):,} with directions, "
          f"{int(table['nutrition_plausible'].sum()):,} with plausible nutrition")


if __name__ == "__main__":
    main()
