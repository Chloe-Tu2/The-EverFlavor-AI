"""MyPlate and the Kaggle CC0 Food.com set: only what the source states, facts only where the policy says so."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


myplate = load("myplate_recipes", "scripts/knowledge/myplate_recipes.py")
kaggle = load("kaggle_cc0_recipes", "scripts/knowledge/kaggle_cc0_recipes.py")


def page(credit: str) -> str:
    ld = {"@graph": [{"@type": "Recipe", "name": "Chicken &amp; Rice",
                      "nutrition": {"calories": "250.5 kcal", "proteinContent": "20 g", "sodiumContent": "300 mg"}}]}
    return (f'<script type="application/ld+json">{json.dumps(ld)}</script>'
            '<span class="mp-recipe-full__detail--label text-bold">Makes:</span>'
            '<span class="mp-recipe-full__detail--data"> 4 Servings </span>'
            '<span class="mp-recipe-full__detail--label text-bold">Cook Time:</span>'
            '<span class="mp-recipe-full__detail--data">1 hour 10 minutes</span>'
            '<div class="field--name-field-mp-ingredients"><ul class="field__items">'
            '<li class="field__item"> 1 pound chicken <span class="notes">(skinless)</span></li>'
            '<li class="field__item"> 2 cups rice </li></ul></div>'
            '<div class="field--name-field-instructions"><div class="field__item"><ol>'
            '<li>Wash hands.</li><li>Cook to 165 degrees F.</li></ol></div></div>'
            f'<span class="field field--name-field-source"><span>Source:</span>'
            f'<span class="field__item"><p>{credit}</p></span> </span>')


def test_myplate_keeps_what_the_page_states():
    record = myplate.parse("chicken-rice", page("USDA Food and Nutrition Service"))
    assert record["recipe_name"] == "Chicken & Rice" and record["servings"] == 4 and record["cook_minutes"] == 70
    assert record["ingredient_lines"] == ["1 pound chicken (skinless)", "2 cups rice"]
    assert record["calories_per_serving"] == 250.5 and record["protein_g"] == 20 and record["fat_g"] is None
    assert record["prep_minutes"] is None and "165 degrees" in record["instructions"]   # nothing guessed


def test_myplate_directions_only_when_the_credit_is_federal():
    adapted = myplate.parse("chicken-rice", page("Recipe adapted from: Food Hero, Oregon State University"))
    assert adapted["instructions"] is None and adapted["ingredient_lines"]   # facts only
    assert myplate.parse("x", "<html>no recipe</html>") is None


def test_myplate_minutes():
    assert myplate.minutes("45 minutes") == 45 and myplate.minutes("1 1/2 hours") == 90
    assert myplate.minutes(None) is None and myplate.minutes("varies") is None


def test_kaggle_cc0_is_facts_only_and_flagged_like_any_recipe():
    raw = pd.DataFrame({"RecipeId": [101.0], "Name": ["Spicy Peanut Noodles"], "CookTime": ["PT10M"],
                        "PrepTime": ["PT15M"], "TotalTime": ["PT25M"], "RecipeCategory": ["Thai"],
                        "Keywords": [np.array(["Thai", "Asian"])],
                        "RecipeIngredientParts": [np.array(["rice noodles", "peanut butter", "soy sauce"])],
                        "Calories": [420.0], "FatContent": [18.0], "SodiumContent": [700.0],
                        "CarbohydrateContent": [50.0], "ProteinContent": [12.0], "RecipeServings": [2.0]})
    chosen = kaggle.choose(raw, set(), 10)
    row = kaggle.build(chosen).iloc[0]
    assert row["source"] == "foodcom_cc0" and row["url"] == "https://www.food.com/recipe/101"
    assert row["contains_peanut"] and row["contains_soy"] and row["origin_country"] == "Thailand"
    assert row["instructions"] is None and row["calories_per_serving"] == 420 and row["minutes"] == 25
    assert kaggle.choose(raw, {"spicy peanut noodles"}, 10).empty   # a title already shared is not added twice
