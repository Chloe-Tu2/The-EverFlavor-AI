# Recipe connections (audit, 2026-12-03)

How many live recipes (`data/demo/`) connect to the atlas: World, zone, region, country, cuisine. Built by `scripts/knowledge/recipe_connections.py` with the label table `data/reference/cuisine_labels.csv` (proposed, team to confirm); the numbers are in `data/knowledge/quality/recipe_connections.json` and each recipe's links, with their evidence, in `data/knowledge/recipe_geo_links.parquet`. Nothing is guessed: a country comes only from the source or a cuisine label naming one country; an area label gives a zone or region, never a country. Model and title-word countries follow review item 45 (kept for review, not counted).

| Measure | All | culinarydb | foodcom_cc0 | huggingface | mpichi |
|---|---:|---:|---:|---:|---:|
| Recipes | 198,273 | 35,325 | 124,968 | 37,823 | 157 |
| country backed by the source | 102,980 (51.9%) | 26,759 (75.8%) | 47,579 (38.1%) | 28,485 (75.3%) | 157 (100.0%) |
| country from a cuisine label (new) | 482 (0.2%) | 0 (0.0%) | 482 (0.4%) | 0 (0.0%) | 0 (0.0%) |
| country-backed (both) | 103,462 (52.2%) | 26,759 (75.8%) | 48,061 (38.5%) | 28,485 (75.3%) | 157 (100.0%) |
| region-backed (an atlas region) | 117,121 (59.1%) | 34,075 (96.5%) | 51,063 (40.9%) | 31,826 (84.1%) | 157 (100.0%) |
| zone only (a region of the world, no finer) | 39,873 (20.1%) | 1,250 (3.5%) | 37,505 (30.0%) | 1,118 (3.0%) | 0 (0.0%) |
| no geographic context | 41,279 (20.8%) | 0 (0.0%) | 36,400 (29.1%) | 4,879 (12.9%) | 0 (0.0%) |
| country from a model: needs review, not counted | 7,314 (3.7%) | 4,457 (12.6%) | 0 (0.0%) | 2,857 (7.6%) | 0 (0.0%) |
| country from a title word: rejected | 105 (0.1%) | 103 (0.3%) | 0 (0.0%) | 2 (0.0%) | 0 (0.0%) |
| conflict recorded | 4,858 (2.5%) | 0 (0.0%) | 4,403 (3.5%) | 455 (1.2%) | 0 (0.0%) |
| cuisine named by the source | 162,990 (82.2%) | 35,325 (100.0%) | 90,987 (72.8%) | 36,521 (96.6%) | 157 (100.0%) |
| discoverable (name, country, cuisine, region, source) | 103,462 (52.2%) | 26,759 (75.8%) | 48,061 (38.5%) | 28,485 (75.3%) | 157 (100.0%) |
| region-discoverable (name, region, source; no country) | 13,659 (6.9%) | 7,316 (20.7%) | 3,002 (2.4%) | 3,341 (8.8%) | 0 (0.0%) |
| cookable (ingredients, instructions, servings, times) | 157 (0.1%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 157 (100.0%) |
| trusted (source tier, link to its page, no conflict) | 158,090 (79.7%) | 0 (0.0%) | 120,565 (96.5%) | 37,368 (98.8%) | 157 (100.0%) |

## Before and after the label table

Before: the foundation baseline (`docs/audits/foundation_baseline.md`), where a region came only through a source country. After: this run.

| Measure | Before | After |
|---|---:|---:|
| country-backed | 102,980 | 103,462 |
| region-backed | 102,980 | 117,121 |
| no country and no region | 87,874 | 81,152 |

## Recipes by atlas zone

| Zone | Recipes | Share |
|---|---:|---:|
| Europe | 61,924 | 31.2% |
| North America | 34,354 | 17.3% |
| Asia | 30,435 | 15.4% |
| Latin America | 17,475 | 8.8% |
| Middle East & North Africa | 5,603 | 2.8% |
| Caribbean | 3,253 | 1.6% |
| Africa | 2,876 | 1.5% |
| Oceania | 1,074 | 0.5% |

## Recipes by atlas region

| Region | Recipes |
|---|---:|
| United States & Canada | 34,354 |
| Mediterranean Europe | 17,189 |
| Mexico & Central America | 14,362 |
| South Asia | 9,641 |
| East Asia | 7,900 |
| Western Europe | 5,661 |
| Southeast Asia | 5,115 |
| Central Europe | 4,526 |
| British Isles | 3,621 |
| Caribbean Islands | 3,253 |
| South America | 3,113 |
| Nordic Countries | 2,954 |
| North Africa | 1,444 |
| Eastern Europe | 1,296 |
| Australasia | 1,062 |
| Southern Africa | 444 |
| Levant | 384 |
| Anatolia | 348 |
| Central Africa | 157 |
| East Africa | 126 |
| Mesopotamia | 110 |
| West Africa | 49 |
| Polynesia | 12 |
