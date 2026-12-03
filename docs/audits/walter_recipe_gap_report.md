# Walter's recipe knowledge: gaps (2026-12-03)

For each of the 3,869 atlas dishes: can Walter answer the cook's seven questions from sourced data only? From `scripts/knowledge/walter_recipe_gaps.py` (the recipe accuracy charter, 2026-12-02). **Audit only:** no answer is written by a model; a missing answer waits for a source.

## Dishes Walter can answer, per question

| Question | Dishes | Share |
|---|---:|---:|
| ingredients | 1712 | 44.2% |
| how much of each | 70 | 1.8% |
| servings | 1288 | 33.3% |
| how long | 1391 | 36.0% |
| variations | 944 | 24.4% |
| similar dishes | 3868 | 100.0% |
| region that cooks it | 3137 | 81.1% |

**How much of each** is 0 for every dish: no recipe source we use keeps amounts with units. 34 dishes have a measured Wikibooks recipe with steps and servings that could answer it if the team adopts that source ([wikibooks_cookbook.md](wikibooks_cookbook.md), review item 44).

## How many of the seven each dish answers

| Questions answered | Dishes |
|---|---:|
| 7 | 2 |
| 6 | 349 |
| 5 | 786 |
| 4 | 404 |
| 3 | 453 |
| 2 | 1522 |
| 1 | 353 |
| 0 | 0 |

## Countries where Walter knows least about cooking (5 dishes or more)

| Country | Dishes | Average answered (of 7) |
|---|---:|---:|
| Bangladesh | 12 | 1.58 |
| Latvia | 5 | 1.60 |
| Botswana | 5 | 1.80 |
| Laos | 5 | 1.80 |
| Luxembourg | 5 | 1.80 |
| Nepal | 14 | 1.86 |
| Maldives | 9 | 1.89 |
| Armenia | 12 | 1.92 |
| Finland | 25 | 1.92 |
| Croatia | 17 | 1.94 |
| Afghanistan | 7 | 2.00 |
| Albania | 5 | 2.00 |
| Austria | 5 | 2.00 |
| Iceland | 7 | 2.00 |
| Kazakhstan | 6 | 2.00 |
| Malta | 7 | 2.00 |
| Nicaragua | 8 | 2.00 |
| Paraguay | 8 | 2.00 |
| Slovenia | 9 | 2.00 |
| Uzbekistan | 6 | 2.00 |

## First to fill: the dishes with the most recipes and a missing answer

The full queue: `data/knowledge/quality/walter_recipe_gaps.json`.

| Dish | Country | Recipes | Missing | Wikibooks candidate |
|---|---:|---:|---:|---:|
| Pork chop | China | 1859 | how much of each, variations |  |
| Pizza | Italy | 1656 | how much of each |  |
| Cheesecake | Germany | 1244 | how much of each, region that cooks it |  |
| Meatball | United States | 1134 | how much of each |  |
| Peanut butter | Canada | 1130 | how much of each |  |
| Potato salad | Germany | 1093 | how much of each, region that cooks it |  |
| Lasagna | Italy | 1018 | how much of each, variations |  |
| Meatloaf | United States | 960 | how much of each |  |
| Ice cream | United States | 892 | how much of each |  |
| Pasta salad | Italy | 825 | how much of each |  |
| Cupcake | United States | 787 | how much of each |  |
| Taco | United States | 784 | how much of each |  |
| Spaghetti | Italy | 731 | how much of each, variations |  |
| Chocolate chip cookie | United States | 728 | how much of each, variations |  |
| Scone | Canada | 704 | how much of each |  |
| Enchilada | United States | 690 | how much of each |  |
| Quiche | France | 679 | how much of each |  |
| Risotto | Italy | 669 | how much of each |  |
| Carrot | France | 666 | how much of each, variations, region that cooks it |  |
| French toast | China | 623 | how much of each |  |
| Gratin | Norway | 595 | how much of each, variations |  |
| Fudge | United States | 588 | how much of each |  |
| Pasta | Italy | 560 | how much of each |  |
| Fried chicken | United States | 557 | how much of each |  |
| Quesadilla | United States | 556 | how much of each |  |
| Cornbread | Turkey | 543 | how much of each |  |
| Bread pudding | Canada | 532 | how much of each |  |
| Cobbler (food) | Canada | 521 | how much of each, variations |  |
| Chowder | Canada | 514 | how much of each |  |
| Frittata | Italy | 508 | how much of each |  |
