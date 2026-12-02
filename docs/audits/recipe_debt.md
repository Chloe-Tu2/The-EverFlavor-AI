# Recipe debt (recipe completion, phase 0, 2026-12-02)

For each of the 3,869 atlas dishes: does one recipe the app links to it have ingredients, measurements, steps, servings, a cooking time from its source and a source link? From `scripts/knowledge/recipe_debt.py`. **Audit only:** nothing is changed or added.

**1,649** dishes have at least one recipe; **0** are recipe complete. 0 dishes lack only measurements.

**Why measurements are missing everywhere:** no source in our tables keeps usable amounts. Food.com's quantities are dropped on purpose (no units, and their count often does not match the ingredients), and CulinaryDB, the Hugging Face set and TheMealDB list ingredient names only in our tables. Completing recipes needs a source with amounts, steps and a link under a licence that allows showing them; nothing is written by a model.

**Levels** (recipe validation rules, 2026-12-02): 0 no recipe, 1 ingredients, 2 + steps, 3 + servings, 4 + prep and cook time, 5 + measurements, 6 + a reviewed source. Only 5 and 6 are complete. A time or serving outside the limits (prep under 48 h, cook under 72 h, 1 to 50 servings) counts as missing and is flagged. The score is the share of the six parts a dish's best recipe has. Not checked yet: that each ingredient maps to a known ingredient, and contradictory quantities.

## Dishes by level (their best recipe)

| Level | Dishes |
|---|---:|
| 0 | 2220 |
| 1 | 231 |
| 2 | 234 |
| 3 | 47 |
| 4 | 1137 |
| 5 | 0 |
| 6 | 0 |

## Flags for review (their best recipe)

| Flag | Dishes |
|---|---:|
| duplicate ingredients | 0 |
| servings out of range | 1 |
| prep time out of range | 0 |
| cook time out of range | 0 |

## Dishes by gap (their best recipe)

| Gap | Dishes |
|---|---:|
| no recipe | 2220 |
| missing measurements | 1649 |
| missing source link | 1518 |
| missing servings | 363 |
| missing cook time | 326 |
| missing prep time | 281 |
| missing steps | 231 |

## Linked recipes by source: share with each gap (%)

| Source | Recipes | missing ingredients | missing measurements | missing steps | missing servings | missing prep time | missing cook time | missing source link |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| culinarydb | 10547 | 0 | 100 | 100 | 100 | 100 | 100 | 100 |
| foodcom | 53717 | 0 | 100 | 0 | 37 | 6 | 13 | 100 |
| huggingface | 9592 | 0 | 100 | 100 | 0 | 100 | 100 | 0 |
| themealdb | 176 | 0 | 100 | 0 | 100 | 100 | 100 | 5 |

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
