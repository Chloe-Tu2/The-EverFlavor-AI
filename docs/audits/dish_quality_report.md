# Dish quality (2026-11-30)

How complete each of our 3,201 dishes is, not how many there are. The completeness score (0-100) weighs: image 20 (by its level in `image_coverage_report.md`), story 15, family 10, country of origin 10, region 10, fun facts 10, versions 10, related dishes 10, a recipe 5. **rich** = 70 or more, **fair** = 40 to 69, **thin** = under 40. Per dish: `data/knowledge/quality/dish_quality.json`.

**579 rich (15%), 1,567 fair (41%), 1,723 thin (45%).** Average 44 of 100.

## The parts, and what is missing

Twelve parts, each from a source we already use (the score is built from most of them and the region):

| Part | Dishes with it | Missing | What fills it |
|---|---:|---:|---:|
| a summary from its Wikipedia article | 3,868 (100%) | 1 | scripts/knowledge/fetch_knowledge.py |
| its own Wikipedia article to read more | 3,869 (100%) | 0 | fetch_knowledge.py (learn_more 'quick') |
| a country of origin on Wikidata (P495) | 3,032 (78%) | 837 | Wikidata itself: nothing to fill on our side |
| its ingredients on Wikidata (P186, made from) | 2,371 (61%) | 1,498 | Wikidata itself |
| a dish family (notebook 15) | 3,154 (82%) | 715 | notebook 15, when Wikidata files it under one |
| a related dish or version in EverFlavor | 1,325 (34%) | 2,544 | the Food Graph (comes with family and versions) |
| at least one recipe | 1,649 (43%) | 2,220 | a licensed recipe source; never written |
| a real photo of it (its recipe, the dish or a version) | 1,402 (36%) | 2,467 | scripts/dish_photos/ (image_coverage_report.md) |
| fun-fact sentences from its Wikipedia intro | 2,235 (58%) | 1,634 | fetch_knowledge.py |
| story sentences (history, origin, culture) | 1,781 (46%) | 2,088 | fetch_knowledge.py --stories |
| map places in the pilot area for its country | 2,577 (67%) | 1,292 | stores.COUNTRY_CUISINES and the places table |
| how to say it | 33 (1%) | 3,836 | data/reference/dish_pronunciation.csv (a person adds it) |

## By country (20 with the most dishes)

| Country | Dishes | Average score | Rich | Thin |
|---|---:|---:|---:|---:|
| United States | 366 | 60.9 | 40% | 15% |
| Italy | 329 | 43.7 | 16% | 47% |
| Indonesia | 249 | 37.3 | 4% | 51% |
| China | 181 | 52.1 | 19% | 24% |
| Mexico | 112 | 48.8 | 21% | 35% |
| Japan | 109 | 51.0 | 20% | 27% |
| India | 105 | 50.8 | 24% | 34% |
| Canada | 89 | 56.9 | 33% | 24% |
| France | 89 | 51.3 | 25% | 29% |
| Germany | 89 | 42.0 | 9% | 44% |
| Greece | 88 | 46.8 | 22% | 39% |
| Philippines | 87 | 40.5 | 9% | 46% |
| South Korea | 79 | 41.8 | 8% | 49% |
| Thailand | 77 | 41.8 | 8% | 44% |
| Portugal | 72 | 32.7 | 1% | 74% |
| Vietnam | 72 | 36.3 | 8% | 54% |
| United Kingdom | 69 | 62.1 | 49% | 17% |
| Poland | 68 | 45.1 | 18% | 43% |
| Turkey | 65 | 38.4 | 11% | 51% |
| Australia | 60 | 51.1 | 22% | 30% |

## Remediation plan

Most points can come from sources and scripts we already have, in this order of value for effort:

1. **how to say it** for 3,836 dishes: data/reference/dish_pronunciation.csv (a person adds it).
2. **a related dish or version in EverFlavor** for 2,544 dishes: the Food Graph (comes with family and versions).
3. **a real photo of it (its recipe, the dish or a version)** for 2,467 dishes: scripts/dish_photos/ (image_coverage_report.md).
4. **at least one recipe** for 2,220 dishes: a licensed recipe source; never written.
5. **story sentences (history, origin, culture)** for 2,088 dishes: fetch_knowledge.py --stories.
6. **fun-fact sentences from its Wikipedia intro** for 1,634 dishes: fetch_knowledge.py.
7. **its ingredients on Wikidata (P186, made from)** for 1,498 dishes: Wikidata itself.
8. **map places in the pilot area for its country** for 1,292 dishes: stores.COUNTRY_CUISINES and the places table.

Origin and ingredients live on Wikidata; where Wikidata has none, the dish stays without them rather than getting a guess. Recipes are never written: a dish without one stays knowledge-only.
