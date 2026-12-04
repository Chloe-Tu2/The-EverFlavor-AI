"""Give the imported recipe collections the columns notebook 01's later steps add, with the same functions.

Notebook 01 adds, after the flags: a dish name from each title (`clean_title`), where the country came from
(`origin_source`: labeled, named, predicted or unknown), where the calories and the time came from
(`nutrition_source`, `minutes_source`). The collections that notebook 01 does not read (Mpichi, MyPlate, the
Kaggle CC0 copy of Food.com) lacked them, so search, Walter and the country pages saw less of them.

Only the steps that need no trained model run here, and nothing is guessed:
- `dish_name`, `name_gloss`, `posted_title` from `clean_title`;
- the country: kept when the source states it (`labeled`), else `unknown`. Never from the title and never
  predicted (normalization criteria, med27-coder, 2026-12-03: a country guessed from the title fails), so
  `origin_confidence` stays empty;
- `nutrition_source` is `listed` where the source gives calories, else empty (no estimate is made);
- `minutes_source` is `recipe` where the source gives a time, else `unknown` (no estimate is made).
`scripts/demo_recipes.py` runs this on those collections before they go to the live site (2026-12-03).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))


def with_notebook_columns(table: pd.DataFrame) -> pd.DataFrame:
    """A copy of `table` with the title, origin-source, nutrition-source and time-source columns filled."""
    from everflavor.dish_names import clean_title
    out = table.copy()
    titles = [clean_title(str(name)) for name in out["recipe_name"]]
    out["dish_name"] = [t["dish_name"] for t in titles]
    out["name_gloss"] = [t["name_gloss"] or None for t in titles]
    out["posted_title"] = [t["posted_title"] or None for t in titles]
    country = out["origin_country"].fillna("Unknown").astype(str)
    out["origin_source"] = np.where(country != "Unknown", "labeled", "unknown")
    out["origin_confidence"] = np.nan
    out["origin_country"] = out["origin_country"].fillna("Unknown")
    out["nutrition_source"] = np.where(out["calories_per_serving"].notna(), "listed", None)
    out["minutes_source"] = np.where(out["minutes"].notna(), "recipe", "unknown")
    return out
