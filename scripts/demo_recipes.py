"""Put the recipes we may publish on the live site (`data/demo/`), capped at 200,000.

The live site (Streamlit Cloud) has only what is in git. Only these sources go there, in this order (the last ones
are cut first when the cap is reached; docs/governance/public_data_policy.md):

- Hugging Face recipes-with-nutrition (the source the first demo used),
- CulinaryDB (CC BY-NC-SA 3.0: non-commercial, with credit, shared under the same licence; docs/sources.md),
- Mpichi, Congolese recipes (CC BY 4.0, with credit), `scripts/knowledge/mpichi_recipes.py`,
- USDA MyPlate Kitchen (public domain), `scripts/knowledge/myplate_recipes.py`,
- Food.com recipes from the Kaggle set labelled CC0, facts only, `scripts/knowledge/kaggle_cc0_recipes.py`.

The first two come from notebook 01's tables; the others from their own tables in `data/knowledge/`, each recipe
in the split it was given there, with notebook 01's title and source columns added by
`scripts/knowledge/recipe_parity.py` (no country from titles, no estimates). Food.com from notebook 01 (research use) and TheMealDB (site terms) stay out. The
rows keep notebook 01's columns, so the live site runs the same code and safety flags as the full data. Run from
the project folder after notebook 01 and those scripts: `python scripts/demo_recipes.py`.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEMO, FULL = ROOT / "data" / "demo", ROOT / "data" / "processed"
SPLITS = ("train", "val", "test")
FROM_NOTEBOOK = ("huggingface", "culinarydb")
KNOWLEDGE = ROOT / "data" / "knowledge"
# Shared sources that notebook 01 does not read, in the order they are kept when the cap is reached
EXTRA = {"mpichi": KNOWLEDGE / "mpichi_recipes.parquet", "myplate": KNOWLEDGE / "myplate_recipes.parquet",
         "foodcom_cc0": KNOWLEDGE / "foodcom_cc0_recipes.parquet"}
SHARED_SOURCES = (*FROM_NOTEBOOK, *EXTRA)
MAX_RECIPES = 200_000   # decided by med27-coder, 2026-12-03 (was 150,000), to test GitHub and Streamlit Cloud


def shared_rows(table: pd.DataFrame, limit: int) -> pd.DataFrame:
    """The rows from the shared sources, at most `limit`, in their order in the table."""
    return table[table["source"].isin(SHARED_SOURCES)].head(max(limit, 0)).reset_index(drop=True)


def parity():
    """scripts/knowledge/recipe_parity.py (a script, not a package)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("recipe_parity", ROOT / "scripts" / "knowledge" / "recipe_parity.py")
    if spec is None or spec.loader is None:
        raise ImportError("scripts/knowledge/recipe_parity.py not found")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def within_cap(parts: list[pd.DataFrame], cap: int) -> list[pd.DataFrame]:
    """The tables in priority order, the later ones cut so that all together hold at most `cap` rows."""
    kept, room = [], cap
    for part in parts:
        kept.append(part.head(max(room, 0)))
        room -= len(kept[-1])
    return kept


def main() -> None:
    notebook = pd.concat([pd.read_parquet(FULL / f"recipes_{s}.parquet") for s in SPLITS], ignore_index=True)
    parts = [shared_rows(notebook[notebook["source"] == source], len(notebook)) for source in FROM_NOTEBOOK]
    # the collections notebook 01 does not read get its title and source columns, without guessing
    parts += [parity().with_notebook_columns(pd.read_parquet(path)) for path in EXTRA.values() if path.exists()]
    rows = pd.concat(within_cap(parts, MAX_RECIPES), ignore_index=True)
    for split in SPLITS:
        out = rows[rows["split"] == split].reset_index(drop=True)
        out.to_parquet(DEMO / f"recipes_{split}.parquet", index=False)
        print(f"recipes_{split}.parquet: {len(out):,} recipes {out['source'].value_counts().to_dict()}")


if __name__ == "__main__":
    main()
