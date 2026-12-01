# Dish image audit (2026-11-30)

The best image each of our 3,201 dishes can show, its licence and credit, and what to fetch next. Reports only: no image was downloaded. Built by `scripts/knowledge/media_audit.py`; per dish in `data/knowledge/media/dish_media_audit.json`.

Levels, best first: a photo of one of its own recipes (100 points), a Commons photo of the dish (90), of a version of it (80), of its family (60, shown as "a dumpling in general"), else the app's pixel-art kitchen (0). A cuisine or country photo is not used, since it would not show the dish.

## Where the dishes stand

| Best level | Dishes | Share |
|---|---:|---:|
| recipe | 1,126 | 29% |
| dish | 267 | 7% |
| variant | 9 | 0% |
| family | 184 | 5% |
| placeholder | 2,283 | 59% |

Statuses: candidate 1,542, verified 1,393, missing 741, fallback 193. Every dish resolves to an image or the placeholder, so no page is empty.

## By zone

| Zone | Dishes | Own photo | Any photo | Fetchable from Wikidata | Average score |
|---|---:|---:|---:|---:|---:|
| Europe | 1,363 | 36% | 41% | 636 | 38.0 |
| Asia | 1,153 | 25% | 31% | 669 | 28.0 |
| North America | 455 | 74% | 79% | 99 | 76.2 |
| Latin America | 289 | 41% | 44% | 110 | 42.2 |
| Middle East & North Africa | 279 | 19% | 23% | 114 | 20.9 |
| Africa | 158 | 16% | 18% | 21 | 17.0 |
| Caribbean | 100 | 53% | 54% | 27 | 53.1 |
| Oceania | 72 | 50% | 51% | 17 | 50.4 |

## By country (20 with the most dishes)

| Country | Dishes | Own photo | Any photo | Fetchable | Average score |
|---|---:|---:|---:|---:|---:|
| United States | 366 | 75% | 80% | 78 | 77.2 |
| Italy | 329 | 40% | 42% | 168 | 40.8 |
| Indonesia | 249 | 13% | 20% | 212 | 17.1 |
| China | 181 | 36% | 41% | 100 | 38.0 |
| Mexico | 112 | 64% | 65% | 32 | 63.9 |
| Japan | 109 | 36% | 45% | 66 | 40.6 |
| India | 105 | 59% | 65% | 36 | 60.4 |
| Canada | 89 | 70% | 74% | 21 | 71.7 |
| France | 89 | 58% | 62% | 36 | 59.3 |
| Germany | 89 | 38% | 42% | 47 | 39.4 |
| Greece | 88 | 51% | 56% | 37 | 53.2 |
| Philippines | 87 | 26% | 31% | 58 | 28.2 |
| South Korea | 79 | 13% | 23% | 67 | 18.0 |
| Thailand | 77 | 35% | 39% | 43 | 36.8 |
| Portugal | 72 | 17% | 18% | 55 | 16.8 |
| Vietnam | 72 | 21% | 24% | 51 | 21.7 |
| United Kingdom | 69 | 62% | 67% | 16 | 64.1 |
| Poland | 68 | 37% | 50% | 38 | 44.1 |
| Turkey | 65 | 22% | 25% | 42 | 22.9 |
| Australia | 60 | 60% | 62% | 16 | 60.5 |

## Rules checked

- Every dish, version and family photo is a Wikimedia Commons file with a licence on the free list (CC0, public domain, CC BY, CC BY-SA) and a credit line; one that fails goes to `review`, never to the page.
- A recipe photo counts only from Food.com, whose photos are CC0 (`docs/sources.md`). 194 dishes have recipe photos only from the Hugging Face set, whose photo licence is not recorded yet: they are not counted until a person confirms it on the dataset page.
- Photos a person turned down (`data/reference/dish_photo_review.csv`) are not used.
- No image is generated, and no photo from a site without a free licence is used.

## Remediation plan

1. **Fetch** the Wikidata images of 1,693 dishes through the existing photo pipeline (`scripts/dish_photos/fetch_dish_photos.py meta`, `download`, `curate`, `write`), which checks each licence and keeps a credit line: 218 high priority (50+ of the 80 points besides the image), 1,475 medium (`image_priority_queue.json`).
2. **No image anywhere** for 783 dishes: Commons search by name is the next source; a person checks each match, as the photo review sheet does today.
3. **Family photos** stand in meanwhile, labelled as the family, never as the dish.

## Approved for collection

1,542 of 1,693 Wikidata images pass the photo pipeline's rules (free licence, an author to credit, a photo type, at least 400 px, not a map or drawing), read from the Commons API without downloading: 192 high priority, 1,350 medium priority, 0 low priority. The rest:

- no author to credit: 30
- smaller than 400 px: 97
- named or described as a map, logo, drawing or label, not a photo: 12
- licence not free: 18
- not a photo: 2

The queue (`data/knowledge/media/approved_image_queue.json`) is for the photo pipeline to fetch once the team agrees; a person then checks each photo by eye before the app shows it.
