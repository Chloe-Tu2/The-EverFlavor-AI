"""Walter's suggestions are cards one click from the recipe, the country and the cuisine (med27-coder, 2026-12-03).

The recipe behind "View recipe" is chosen like every result: it must pass the profile's safety check and leave out
the foods the user skips; with none, the card offers the country instead, never an unchecked recipe.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from everflavor import waiter
from everflavor.dish_knowledge import tidy_dish

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "app" / "app.py").read_text(encoding="utf-8")
TACO = tidy_dish({"qid": "Q1", "name": "Taco", "country": "Mexico", "kind": "dish", "summary": "A Mexican dish."})
MOLE = tidy_dish({"qid": "Q2", "name": "Mole poblano", "country": "Mexico", "kind": "dish",
                  "summary": "A sauce from Puebla."})


def test_a_recommendation_returns_the_dishes_themselves():
    know = waiter.Knowledge([TACO, MOLE])
    reply = waiter.ask("what else should I try?", waiter.Context(dish=TACO, dish_name="taco", knowledge=know))
    assert reply.skill == "recommendation" and [d["name"] for d in reply.dishes] == ["Mole poblano"]
    assert reply.dishes[0]["qid"] == "Q2" and reply.dishes[0]["country"] == "Mexico"
    other = waiter.ask("where is it from?", waiter.Context(dish=TACO, dish_name="taco", knowledge=know))
    assert other.dishes == []   # only suggestions become cards


def test_each_card_offers_recipe_save_country_and_cuisine_in_one_click():
    cards = SOURCE[SOURCE.index("def walter_cards("):SOURCE.index("def photo_for(")]
    for action in ('"View recipe"', '"Saved" if saved else "Save"', 'f"Explore {country}"', 'f"Explore {region.name}"'):
        assert action in cards, action
    assert "on_click=open_from_walter" in cards and "on_click=go_to_place" in cards


def test_the_recipe_behind_a_card_passes_the_same_safety_check():
    best = SOURCE[SOURCE.index("def best_recipe_for("):SOURCE.index("def open_from_walter(")]
    assert "passes_safety_filter(r, profile.avoid, profile.vegetarian, profile.vegan" in best
    assert "drop_skipped(" in best and "profile.skip" in best
    assert 'sort_values("quality_score", ascending=False' in best   # the richest fitting recipe first


def test_the_recipe_page_opens_outside_walters_popover():
    corner = SOURCE.index('with st.container(key="walter-corner"), st.popover(')
    opened = SOURCE.index('opened = st.session_state.pop("walter_open", None)')
    assert corner < opened and "dish_page(hit.iloc[0], opened[1])" in SOURCE[opened:opened + 300]
