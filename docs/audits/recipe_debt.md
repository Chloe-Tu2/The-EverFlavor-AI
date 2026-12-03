# Recipe debt (recipe completion, phase 0, 2026-12-02)

For each of the 3,869 atlas dishes: does one recipe the app links to it have ingredients, measurements, steps, servings, a cooking time from its source and a source link? From `scripts/knowledge/recipe_debt.py`. **Audit only:** nothing is changed or added.

**1,649** dishes have at least one recipe; **0** are recipe complete. 0 dishes lack only measurements.

**Why measurements are missing everywhere:** no source in our tables keeps usable amounts. Food.com's quantities are dropped on purpose (no units, and their count often does not match the ingredients), and CulinaryDB, the Hugging Face set and TheMealDB list ingredient names only in our tables. Completing recipes needs a source with amounts, steps and a link under a licence that allows showing them; nothing is written by a model.

**Levels** (recipe validation rules, 2026-12-02): 0 no recipe, 1 ingredients, 2 + steps, 3 + servings, 4 + prep and cook time, 5 + measurements, 6 + a reviewed source. Only 5 and 6 are complete. A time or serving outside the limits (prep under 48 h, cook under 72 h, 1 to 50 servings) counts as missing and is flagged. The score is the share of the six parts a dish's best recipe has. Not checked yet: that each ingredient maps to a known ingredient, and contradictory quantities.

## Recipe debt in numbers

**Total recipe debt: 19,908** missing parts of 27,083 (seven parts per dish; a dish with no recipe owes all seven). Average score of the dishes with a recipe: **71.0%**; of all 74,032 linked recipes: 60.3%. Dishes at 90% or more: 0; under 50%: 272.

| Score band (dishes with a recipe) | Dishes |
|---|---:|
| 90-100% | 0 |
| 70-89% | 1137 |
| 50-69% | 240 |
| under 50% | 272 |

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

## Countries with the largest recipe debt

| Country | Dishes | With a recipe | Average score | Debt |
|---|---:|---:|---:|---:|
| Italy | 329 | 157 | 68.4 | 1638 |
| Indonesia | 249 | 41 | 72.1 | 1561 |
| United States | 366 | 306 | 77.2 | 1127 |
| China | 181 | 70 | 70.8 | 963 |
| Japan | 109 | 48 | 70.0 | 557 |
| South Korea | 79 | 14 | 34.6 | 520 |
| Philippines | 87 | 37 | 56.7 | 476 |
| India | 105 | 69 | 63.9 | 465 |
| Germany | 89 | 40 | 67.0 | 458 |
| Vietnam | 72 | 16 | 71.7 | 435 |
| Portugal | 72 | 18 | 64.7 | 432 |
| Mexico | 112 | 80 | 75.8 | 415 |
| Thailand | 77 | 27 | 77.6 | 413 |
| Greece | 88 | 51 | 70.1 | 397 |
| Turkey | 65 | 17 | 71.5 | 381 |
| Poland | 68 | 25 | 80.4 | 355 |
| France | 89 | 60 | 73.9 | 351 |
| Nigeria | 50 | 7 | 64.1 | 322 |
| Brazil | 51 | 15 | 49.9 | 309 |
| Spain | 55 | 21 | 65.8 | 299 |

## Cuisine families by recipe debt (dishes with a recipe)

| Cuisine family | Dishes | Average score | Debt |
|---|---:|---:|---:|
| Other | 742 | 77.7 | 1690 |
| European | 404 | 64.8 | 1199 |
| Asian | 277 | 65.6 | 826 |
| Latin American | 141 | 66.9 | 407 |
| Middle Eastern | 39 | 59.7 | 126 |
| African | 46 | 72.3 | 120 |

## The most complete dishes (best recipe)

| Dish | Country | Best recipe | Source | Level | Score |
|---|---:|---:|---:|---:|---:|
| Acini di pepe | Italy | acini di pepe ambrosia salad | foodcom | 4 | 83 |
| Adobada | United States | pork adobada | foodcom | 4 | 83 |
| Adobo (Filipino dish) | Philippines | better than my mama s chicken adobo | foodcom | 4 | 83 |
| Afelia | Cyprus | coriander pork afelia | foodcom | 4 | 83 |
| Agedashi dōfu | Japan | agedashi dofu | foodcom | 4 | 83 |
| Aguachile | Mexico | aguachiles | foodcom | 4 | 83 |
| Al ajillo | Mexico | camarones al ajillo garlic shrimp | foodcom | 4 | 83 |
| Al pastor | Mexico | el torito tacos pescados al pastor fresh fish tacos | foodcom | 4 | 83 |
| Alfajor | Mexico | alfajor de maicena cornstarch alfajor | foodcom | 4 | 83 |
| Aligot | France | aligot | foodcom | 4 | 83 |
