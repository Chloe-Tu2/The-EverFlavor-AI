# Recipe debt (recipe completion, phase 0, 2026-12-02)

For each of the 3,869 atlas dishes: does one recipe the app links to it have ingredients, measurements, steps, servings, a cooking time from its source and a source link? From `scripts/knowledge/recipe_debt.py`. **Audit only:** nothing is changed or added.

**1,649** dishes have at least one recipe; **0** are recipe complete. 0 dishes lack only measurements.

**Why measurements are missing everywhere:** no source in our tables keeps usable amounts. Food.com's quantities are dropped on purpose (no units, and their count often does not match the ingredients), and CulinaryDB, the Hugging Face set and TheMealDB list ingredient names only in our tables. Completing recipes needs a source with amounts, steps and a link under a licence that allows showing them; nothing is written by a model.

## Dishes by gap (their best recipe)

| Gap | Dishes |
|---|---:|
| no recipe | 2220 |
| missing measurements | 1649 |
| missing source link | 1479 |
| missing servings | 322 |
| missing times | 300 |
| missing steps | 270 |

## Linked recipes by source: share with each gap (%)

| Source | Recipes | missing ingredients | missing measurements | missing steps | missing servings | missing times | missing source link |
|---|---:|---:|---:|---:|---:|---:|---:|
| culinarydb | 10547 | 0 | 100 | 100 | 100 | 100 | 100 |
| foodcom | 53717 | 0 | 100 | 0 | 37 | 0 | 100 |
| huggingface | 9592 | 0 | 100 | 100 | 0 | 100 | 0 |
| themealdb | 176 | 0 | 100 | 0 | 100 | 100 | 5 |

## Countries with the most incomplete dishes

| Country | Incomplete dishes |
|---|---:|
| United States | 366 |
| Italy | 329 |
| Indonesia | 249 |
| China | 181 |
| Mexico | 112 |
| Japan | 109 |
| India | 105 |
| Canada | 89 |
| France | 89 |
| Germany | 89 |
| Greece | 88 |
| Philippines | 87 |
| South Korea | 79 |
| Thailand | 77 |
| Portugal | 72 |
