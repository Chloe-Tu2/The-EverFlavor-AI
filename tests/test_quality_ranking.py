"""The Recipe Quality Score and the ranking rule (docs/architecture/recipe_ranking.md, med27-coder 2026-12-03)."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from everflavor.quality import WEIGHTS, quality_parts, quality_score, verified_image
from everflavor.recommend import RELEVANCE_WEIGHT, baseline_recommend, rank_by_quality


def recipe(name: str, **values: object) -> dict:
    base = {"recipe_id": name, "recipe_name": name, "source": "huggingface", "ingredient_list": ["rice", "tomato"],
            "ingredient_lines": None, "servings": None, "prep_minutes": None, "cook_minutes": None, "minutes": None,
            "instructions": None, "url": None, "origin_source": "unknown", "cuisine_labeled": False,
            "image_url": None, "photo_ok": None, "thumb_url": None, "file_page": None}
    return {**base, **values}


FULL = {"ingredient_lines": ["2 cups rice"], "servings": 4, "prep_minutes": 10, "cook_minutes": 30,
        "instructions": "Cook.", "url": "https://example.org/r", "origin_source": "labeled", "cuisine_labeled": True,
        "image_url": "https://example.org/p.jpg", "photo_ok": True}


def test_the_weights_add_to_100_and_a_full_recipe_scores_100():
    assert sum(WEIGHTS.values()) == 100
    df = pd.DataFrame([recipe("Jollof rice", **FULL)])
    assert quality_score(df, {"huggingface"}, {"Jollof rice"}).tolist() == [100]


def test_only_checked_photos_count():
    df = pd.DataFrame([
        recipe("own, checked", image_url="https://x.org/a.jpg", photo_ok=True),
        recipe("own, unchecked", image_url="https://x.org/b.jpg", photo_ok=None),
        recipe("own, turned down", image_url="https://x.org/c.jpg", photo_ok=False),
        recipe("dish photo", thumb_url="https://upload.wikimedia.org/a.jpg",
               file_page="https://commons.wikimedia.org/wiki/File:A.jpg"),
        recipe("none"),
    ])
    assert verified_image(df).tolist() == [True, False, False, True, False]


def test_parts_follow_the_documented_points():
    parts = quality_parts(pd.DataFrame([recipe("x", **FULL)]), {"huggingface"}, None).iloc[0]
    assert parts.to_dict() == {"image": 20, "completeness": 30, "provenance": 25, "mapping": 15,
                               "conflict_free": 0}   # no atlas links given: nobody gets those points
    model_country = quality_parts(pd.DataFrame([recipe("y", origin_source="predicted")])).iloc[0]
    assert model_country["mapping"] == 0   # a model's country is not source-backed


def frame(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    df["quality_score"] = quality_score(df, {"huggingface"}, set(df["recipe_id"]))
    return df


def test_equally_relevant_the_richer_recipe_comes_first():
    df = frame([recipe("Jollof rice variant", calories_per_serving=500),
                recipe("Jollof rice", calories_per_serving=500, **FULL)])
    assert rank_by_quality(df, 500)["recipe_name"].tolist() == ["Jollof rice", "Jollof rice variant"]


def test_a_better_name_match_always_wins_over_an_image():
    df = frame([recipe("Pasta salad with shrimp", calories_per_serving=500, **FULL),
                recipe("Italian pasta", calories_per_serving=500)])
    df["name_match"] = [0, 2]
    assert rank_by_quality(df, 500)["recipe_name"].iloc[0] == "Italian pasta"


def test_quality_is_30_percent_relevance_70():
    assert RELEVANCE_WEIGHT == 0.7
    # B is 10% closer to the calorie target (7 points of relevance) but 50 points poorer (15 points): A first
    df = frame([recipe("B", calories_per_serving=500), recipe("A", calories_per_serving=550, **FULL)])
    assert rank_by_quality(df, 500)["recipe_name"].tolist() == ["A", "B"]
    # Far from the target, quality cannot rescue it: 100% off is 70 points of relevance lost
    df = frame([recipe("near", calories_per_serving=500), recipe("far", calories_per_serving=1000, **FULL)])
    assert rank_by_quality(df, 500)["recipe_name"].tolist() == ["near", "far"]


def test_baseline_recommend_keeps_its_old_order_without_a_score():
    rows = [{**recipe(n, calories_per_serving=c), "cuisine_family": "Other", "nutrition_plausible": True,
             "vegetarian": True, "vegan": False, "contains_gluten": False} for n, c in (("a", 700), ("b", 510))]
    out = baseline_recommend(pd.DataFrame(rows), calorie_target=500, top_n=2)
    assert out["recipe_name"].tolist() == ["b", "a"]
