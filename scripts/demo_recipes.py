"""Put the freely licensed recipes of the full data on the live site (`data/demo/`), capped at 150,000.

The live site (Streamlit Cloud) has only what is in git. Only sources whose licence lets us share them go there:

- Hugging Face recipes-with-nutrition (the source the first demo used),
- CulinaryDB (CC BY-NC-SA 3.0: non-commercial, with credit, shared under the same licence; docs/sources.md).

Food.com (research use) and TheMealDB (site terms) stay out. The rows keep notebook 01's columns and splits, so the
live site runs the same code and safety flags as a computer with the full data. Run from the project folder after
notebook 01: `python scripts/demo_recipes.py`. Then `python scripts/demo_extras.py` is not needed for the recipes
(the countries are already in these rows).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEMO, FULL = ROOT / "data" / "demo", ROOT / "data" / "processed"
SPLITS = ("train", "val", "test")
SHARED_SOURCES = ("huggingface", "culinarydb")
MAX_RECIPES = 150_000   # what GitHub and Streamlit Cloud's memory take without trouble (decided 2026-12-03)


def shared_rows(table: pd.DataFrame, limit: int) -> pd.DataFrame:
    """The rows from the shared sources, at most `limit`, in their order in the table."""
    return table[table["source"].isin(SHARED_SOURCES)].head(max(limit, 0)).reset_index(drop=True)


def main() -> None:
    tables = {s: pd.read_parquet(FULL / f"recipes_{s}.parquet") for s in SPLITS}
    total = sum(int(t["source"].isin(SHARED_SOURCES).sum()) for t in tables.values())
    share = min(1.0, MAX_RECIPES / total) if total else 0.0
    for split, table in tables.items():
        rows = shared_rows(table, int(table["source"].isin(SHARED_SOURCES).sum() * share))
        rows.to_parquet(DEMO / f"recipes_{split}.parquet", index=False)
        print(f"recipes_{split}.parquet: {len(rows):,} recipes {rows['source'].value_counts().to_dict()}")


if __name__ == "__main__":
    main()
