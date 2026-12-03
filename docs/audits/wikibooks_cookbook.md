# Wikibooks Cookbook: recipes for our atlas (2026-12-03)

From the official dump `enwikibooks-20261201-pages-articles.xml.bz2` (no scraping), read by `scripts/knowledge/wikibooks_cookbook.py`. Licence CC BY-SA 4.0 (Wikibooks contributors): each recipe carries its page link and the credit. **Review item 44 answered: adopted (below); values as written, never filled in.**

## What the recipe pages hold

| Measure | Pages |
|---|---:|
| recipe pages | 3675 |
| with ingredients | 3428 |
| measured (75% of the lines with an amount, 3 lines or more) | 2413 |
| with numbered steps | 3385 |
| with servings (as written; a range stays a range) | 459 |
| with a yield but no servings | 164 |
| with a time (as written; a range stays a range) | 290 |
| with a prep or a cook time of its own | 31 |
| with a time written in at least one step | 2238 |
| with an oven or frying temperature in the steps | 918 |
| tagged "Incomplete recipe" by Wikibooks editors | 87 |
| with conflicting servings or times inside the page | 3 |
| measured, with steps and servings, not tagged incomplete | 252 |

## Against our atlas

386 atlas dishes have a Wikibooks recipe of the same name; **34** have one that is measured, with steps and servings. By the level of their best recipe today:

| Level now | Dishes with a full Wikibooks candidate |
|---|---:|
| 0 | 9 |
| 1 | 1 |
| 2 | 2 |
| 3 | 1 |
| 4 | 21 |

## Adopted (review item 44, med27-coder, 2026-12-03)

**334** Wikibooks recipes (225 measured) now give **289** atlas dishes a recipe with its credit: pages matched to a dish, with ingredients and numbered steps, not tagged incomplete. They are in `data/knowledge/wikibooks_recipes.jsonl` (CC BY-SA 4.0). Every value is as the page writes it: the total, prep and cook times, each step's times and temperatures. One total time counts for prep and cook when the page gives no split; the split is never worked out. A conflict inside a page empties that field.

## Conflicts inside a page (kept for review, none picked)

| Page | Conflict |
|---|---:|
| [Cookbook:Pea Soup (Québécois Style)](https://en.wikibooks.org/wiki/Cookbook:Pea_Soup_(Québécois_Style)) | time: 280 min vs 270 min |
| [Cookbook:Jollof Rice](https://en.wikibooks.org/wiki/Cookbook:Jollof_Rice) | servings: 4 vs 6; time: 90 min vs 60 min |
| [Cookbook:Abacha](https://en.wikibooks.org/wiki/Cookbook:Abacha) | servings: 5 vs 6 |

## Cuisine categories with the most recipe pages

| Category | Pages |
|---|---:|
| Main course recipes | 469 |
| Vegetarian recipes | 366 |
| Boiled recipes | 309 |
| Baking recipes | 301 |
| Vegan recipes | 249 |
| Baked recipes | 235 |
| Side dish recipes | 223 |
| Pan fried recipes | 186 |
| Inexpensive recipes | 182 |
| Indian recipes | 141 |
| Breakfast recipes | 132 |
| United States recipes | 122 |
| Grilled recipes | 122 |
| Italian recipes | 117 |
| Appetizer recipes | 114 |
| Deep fried recipes | 106 |
| African recipes | 82 |
| Naturally gluten-free recipes | 78 |
| Fried recipes | 74 |
| Halal recipes | 68 |
