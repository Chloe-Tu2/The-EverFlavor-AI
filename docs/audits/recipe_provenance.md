# Recipe provenance and stated temperatures (2026-12-02)

All 291,755 recipes in our tables, from `scripts/knowledge/recipe_provenance.py`. Per-source facts (licence, version, tier) are in `data/reference/recipe_sources.csv`, as written in [sources.md](../sources.md). **Audit only:** no recipe is changed, dropped or given a value.

## Provenance

Provenance missing (source not in the table): **0**. Recipes without their own link: **253,375** (86.8%). By evidence tier: C 256,430, D 35,325. No source is tier A or B yet, so no recipe can reach level 6; the candidate for both is the Wikibooks Cookbook (review item 44).

| Source | Licence | Tier | Recipes | With own link | Review |
|---|---:|---:|---:|---:|---:|
| culinarydb | CC BY-NC-SA 3.0 (non-commercial with credit) | D | 35325 | 0 | not reviewed |
| foodcom | See the dataset page (research use) | C | 218024 | 0 | not reviewed |
| huggingface | See the dataset page | C | 37823 | 37823 | not reviewed |
| themealdb | See the site's terms | C | 583 | 557 | not reviewed |

## Temperatures the steps state

76,645 recipes state an oven, frying or other temperature in their steps. Of the 181,669 recipes with meat, poultry, fish or eggs, **2,523** give a doneness temperature or call for a thermometer. A safe minimum internal temperature would come from USDA FSIS's chart as a separate food safety note, never written into a recipe's steps.

| Source | Recipes | State a temperature | Meat, poultry, fish or eggs | With doneness |
|---|---:|---:|---:|---:|
| culinarydb | 35325 | 0 | 21942 | 0 |
| foodcom | 218024 | 76438 | 139153 | 2512 |
| huggingface | 37823 | 0 | 20155 | 0 |
| themealdb | 583 | 207 | 419 | 11 |
