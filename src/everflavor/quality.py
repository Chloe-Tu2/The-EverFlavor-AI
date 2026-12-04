"""The Recipe Quality Score (0-100): how complete, source-backed and well-connected a recipe is.

The Recipe Quality Ranking Rule (med27-coder, 2026-12-03; docs/architecture/recipe_ranking.md):
search relevance always comes first; among equally relevant recipes, a higher quality score ranks first. A score
never hides a recipe and never overrides a safety check or relevance: it only orders recipes that are otherwise
alike. The app shows each recipe's score, so the order is never hidden.

Parts (100 in all):
- verified image, 20: the recipe's own photo that passed the photo checks, or the team-reviewed photo of its
  dish; a placeholder, a generated image, an unchecked or a turned-down photo counts 0;
- completeness, 30: ingredients, measurements, servings, prep time, cook or total time, instructions, 5 each;
- provenance, 25: the source is documented with a tier (10) and the recipe links to its own page (15);
- cuisine mapping, 15: a country the source gives (10, never a model's or a title word's) and a cuisine the
  source names (5);
- conflict-free, 10: the atlas links (`data/knowledge/recipe_geo_links.parquet`) record no conflict for it.
"""
from __future__ import annotations

from collections.abc import Collection

import numpy as np
import pandas as pd

WEIGHTS = {"image": 20, "completeness": 30, "provenance": 25, "mapping": 15, "conflict_free": 10}
COMPLETENESS_FIELDS = 6   # ingredients, measurements, servings, prep time, cook or total time, instructions

__all__ = ["COMPLETENESS_FIELDS", "WEIGHTS", "quality_parts", "quality_score", "verified_image"]


def _present(df: pd.DataFrame, column: str) -> pd.Series:
    if column not in df:
        return pd.Series(False, index=df.index)
    values = df[column]
    text = values.astype(str).str.strip()
    return values.notna() & ~text.isin(["", "nan", "None", "[]", "Unknown", "<NA>"])


def _is_true(df: pd.DataFrame, column: str) -> pd.Series:
    if column not in df:
        return pd.Series(False, index=df.index)
    return df[column].map(_true).astype(bool)


def _true(value: object) -> bool:
    """True only for a real true value (True, numpy's True, 1); text, missing and false are False."""
    if isinstance(value, bool | np.bool_):
        return bool(value)
    return isinstance(value, int | np.integer) and int(value) == 1


def verified_image(df: pd.DataFrame) -> pd.Series:
    """True where the recipe shows a checked photo: its own (https, and the checks passed: photo_ok true) or the
    reviewed photo of its dish (a Wikimedia Commons file the review kept). Missing or unchecked counts false."""
    own = _present(df, "image_url") & df.get("image_url", pd.Series("", index=df.index)).astype(str).str.startswith(
        "https://") & _is_true(df, "photo_ok")
    commons = "https://commons.wikimedia.org/"
    dish = (df.get("thumb_url", pd.Series("", index=df.index)).astype(str).str.startswith(
        ("https://upload.wikimedia.org/", commons))
        & df.get("file_page", pd.Series("", index=df.index)).astype(str).str.startswith(commons))
    return (own | dish).astype(bool)


def quality_parts(df: pd.DataFrame, tiered_sources: Collection[str] = (),
                  conflict_free: Collection[str] | None = None) -> pd.DataFrame:
    """Each part of the score, in points, one row per recipe (aligned with `df`).

    Args:
        df: Recipe rows (the app's table).
        tiered_sources: Sources documented with a tier (data/reference/recipe_sources.csv).
        conflict_free: Recipe ids the atlas links found no conflict for; None when the links are not there (then
            no recipe gets those points, so the order among recipes is unchanged by them).
    """
    measured = _present(df, "ingredient_lines") & df.get(
        "ingredient_lines", pd.Series("", index=df.index)).astype(str).str.contains(r"\d", regex=True)
    times = _present(df, "cook_minutes") | _present(df, "minutes")
    fields = [_present(df, "ingredient_list"), measured, _present(df, "servings"), _present(df, "prep_minutes"),
              times, _present(df, "instructions")]
    filled = sum(f.astype(int) for f in fields)
    source = df.get("source", pd.Series("", index=df.index)).astype(str)
    link = df.get("url", pd.Series("", index=df.index)).astype(str).str.startswith("http")
    given = df.get("origin_source", pd.Series("", index=df.index)).astype(str).eq("labeled")
    ids = df.get("recipe_id", pd.Series("", index=df.index)).astype(str)
    clean = ids.isin(set(conflict_free)) if conflict_free is not None else pd.Series(False, index=df.index)
    return pd.DataFrame({
        "image": verified_image(df).astype(int) * WEIGHTS["image"],
        "completeness": filled * WEIGHTS["completeness"] / COMPLETENESS_FIELDS,
        "provenance": source.isin(set(tiered_sources)).astype(int) * 10 + link.astype(int) * 15,
        "mapping": given.astype(int) * 10 + _is_true(df, "cuisine_labeled").astype(int) * 5,
        "conflict_free": clean.astype(int) * WEIGHTS["conflict_free"],
    }, index=df.index)


def quality_score(df: pd.DataFrame, tiered_sources: Collection[str] = (),
                  conflict_free: Collection[str] | None = None) -> pd.Series:
    """The Recipe Quality Score, 0 to 100, rounded to whole points."""
    return quality_parts(df, tiered_sources, conflict_free).sum(axis=1).round().astype(int)
