# Recipe debt (recipe completion, phase 0, 2026-12-03)

For each of the 3,869 atlas dishes: does one recipe the app links to it have ingredients, measurements, steps, servings, a cooking time from its source and a source link? From `scripts/knowledge/recipe_debt.py`. **Audit only:** nothing is changed or added.

**1,712** dishes have at least one recipe; **12** are recipe complete. 2 dishes lack only measurements.

**Why measurements are missing everywhere:** no source in our tables keeps usable amounts. Food.com's quantities are dropped on purpose (no units, and their count often does not match the ingredients), and CulinaryDB, the Hugging Face set and TheMealDB list ingredient names only in our tables. Completing recipes needs a source with amounts, steps and a link under a licence that allows showing them; nothing is written by a model.

**Levels** (recipe validation rules, 2026-12-02): 0 no recipe, 1 ingredients, 2 + steps, 3 + servings, 4 + prep and cook time, 5 + measurements, 6 + a reviewed source. Only 5 and 6 are complete. A time or serving outside the limits (prep under 48 h, cook under 72 h, 1 to 50 servings) counts as missing and is flagged. The score is the share of the six parts a dish's best recipe has. Not checked yet: that each ingredient maps to a known ingredient, and contradictory quantities.

## Recipe debt in numbers

**Total recipe debt: 19,572** missing parts of 27,083 (seven parts per dish; a dish with no recipe owes all seven). Average score of the dishes with a recipe: **63.1%**; of all 74,366 linked recipes: 55.5%. Dishes at 90% or more: 14; under 50%: 211.

| Score band (dishes with a recipe) | Dishes |
|---|---:|
| Complete (90-100) | 14 |
| Strong (70-89) | 1193 |
| Partial (50-69) | 294 |
| Weak (30-49) | 90 |
| Stub (0-29) | 121 |

## Dishes by level (their best recipe)

| Level | Dishes |
|---|---:|
| 0 | 2157 |
| 1 | 209 |
| 2 | 303 |
| 3 | 52 |
| 4 | 1136 |
| 5 | 12 |
| 6 | 0 |

## Flags for review (their best recipe)

| Flag | Dishes |
|---|---:|
| duplicate ingredients | 1 |
| servings out of range | 1 |
| prep time out of range | 0 |
| cook time out of range | 0 |

## Dishes by gap (their best recipe)

| Gap | Dishes |
|---|---:|
| no recipe | 2157 |
| missing measurements | 1642 |
| missing source link | 1496 |
| missing servings | 424 |
| missing cook time | 372 |
| missing prep time | 330 |
| missing steps | 209 |

## Linked recipes by source: share with each gap (%)

| Source | Recipes | missing ingredients | missing measurements | missing steps | missing servings | missing prep time | missing cook time | missing source link |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| culinarydb | 10547 | 0 | 100 | 100 | 100 | 100 | 100 | 100 |
| foodcom | 53717 | 0 | 100 | 0 | 37 | 2 | 9 | 100 |
| huggingface | 9592 | 0 | 100 | 100 | 0 | 100 | 100 | 0 |
| themealdb | 176 | 0 | 100 | 0 | 100 | 100 | 100 | 5 |
| wikibooks | 334 | 0 | 33 | 0 | 86 | 93 | 94 | 0 |

## Countries with the largest recipe debt

| Country | Dishes | With a recipe | Average score | Debt |
|---|---:|---:|---:|---:|
| Italy | 329 | 158 | 60.9 | 1628 |
| Indonesia | 249 | 45 | 64.7 | 1542 |
| United States | 366 | 309 | 66.2 | 1115 |
| China | 181 | 70 | 61.7 | 963 |
| Japan | 109 | 49 | 62.2 | 550 |
| South Korea | 79 | 15 | 36.7 | 517 |
| Philippines | 87 | 40 | 54.5 | 464 |
| India | 105 | 70 | 58.1 | 454 |
| Germany | 89 | 42 | 61.2 | 446 |
| Portugal | 72 | 18 | 57.8 | 432 |
| Vietnam | 72 | 18 | 63.9 | 425 |
| Thailand | 77 | 27 | 66.7 | 413 |
| Mexico | 112 | 81 | 65.8 | 409 |
| Greece | 88 | 51 | 61.4 | 397 |
| Turkey | 65 | 17 | 62.9 | 381 |
| Poland | 68 | 26 | 67.7 | 352 |
| France | 89 | 61 | 64.8 | 346 |
| Brazil | 51 | 15 | 48.0 | 309 |
| Spain | 55 | 21 | 62.4 | 296 |
| Canada | 89 | 71 | 66.9 | 288 |

## Cuisine families by recipe debt (dishes with a recipe)

| Cuisine family | Dishes | Average score | Debt |
|---|---:|---:|---:|
| Other | 734 | 66.9 | 1659 |
| European | 391 | 58.8 | 1135 |
| Asian | 270 | 58.5 | 794 |
| Latin American | 133 | 60.5 | 373 |
| (none) | 104 | 68.8 | 290 |
| Middle Eastern | 36 | 56.7 | 112 |
| African | 44 | 64.5 | 110 |

## The most complete dishes (best recipe)

| Dish | Country | Best recipe | Source | Level | Score |
|---|---:|---:|---:|---:|---:|
| Asaro (food) | Nigeria | Asaro | wikibooks | 5 | 100 |
| Chakalaka | South Africa | Chakalaka | wikibooks | 5 | 100 |
| Dibi (food) | Senegal | Dibi | wikibooks | 5 | 100 |
| Doubles (food) | Trinidad and Tobago | Doubles | wikibooks | 5 | 100 |
| Dovga | Azerbaijan | Dovga | wikibooks | 5 | 100 |
| Focaccia | Italy | Focaccia | wikibooks | 5 | 100 |
| Fårikål | Norway | Fårikål | wikibooks | 5 | 100 |
| Kheer | India | Kheer | wikibooks | 5 | 100 |
| Kuli-kuli | Nigeria | Kuli-kuli | wikibooks | 5 | 100 |
| Miyan taushe | Nigeria | Miyan Taushe | wikibooks | 5 | 100 |
