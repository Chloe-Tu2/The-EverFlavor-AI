"""The live site's recipes (data/demo) come only from sources we may share, and stay under the cap."""
import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("demo_recipes", ROOT / "scripts" / "demo_recipes.py")
assert spec and spec.loader
demo_recipes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo_recipes)


def test_only_shared_sources_are_kept_up_to_the_limit():
    table = pd.DataFrame({"source": ["foodcom", "huggingface", "themealdb", "culinarydb", "huggingface"],
                          "recipe_name": list("abcde")})
    assert list(demo_recipes.shared_rows(table, 10)["recipe_name"]) == ["b", "d", "e"]
    assert list(demo_recipes.shared_rows(table, 2)["recipe_name"]) == ["b", "d"]
    assert demo_recipes.shared_rows(table, -1).empty


def test_the_committed_demo_data_has_no_restricted_source_and_respects_the_cap():
    total = 0
    for split in ("train", "val", "test"):
        sources = pd.read_parquet(ROOT / "data" / "demo" / f"recipes_{split}.parquet", columns=["source"])["source"]
        assert set(sources) <= set(demo_recipes.SHARED_SOURCES)
        total += len(sources)
    assert 0 < total <= demo_recipes.MAX_RECIPES
