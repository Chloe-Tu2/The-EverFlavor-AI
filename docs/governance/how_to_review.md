# How to review

For everyone on the team (2026-11-29). Each review below is a CSV file in the repository. Open it in Excel,
LibreOffice or VS Code, fill in only the answer columns of the rows you checked, save it as CSV (UTF-8), and open a
pull request, as Eva did for the cuisine photos (PR 79). Rows you leave empty stay open, and the scripts keep your
answers when they run again. Split a big sheet by row range so two people never edit the same rows.

## The answer words

Every script reads the answer column the same way (`src/everflavor/review_words.py`):

| You write | It means |
|---|---|
| `yes`, `keep`, `add`, `ok` | keep it, use it |
| `no`, `drop`, `skip`, `wrong` | do not use it |
| `fix` | keep it after a correction (say what in `note`) |
| anything else, or empty | not answered yet |

Always put your name in `reviewer`, or the answer does not count. A short `note` or `reason` helps the next person.

## Before 0.8.0

### Dish photos (the last release review)

- Look at: the numbered pages `photos_001_numbers_1-12.jpg` to `photos_096_...` (shared by the team; made with
  `python -I scripts/dish_photos/fetch_approved.py numbered` on the computer that has the staged photos). Each photo
  has a big number, its dish name and its Wikidata id.
- Fill in: `data/knowledge/review/dish_photo_numbers.csv`, one row per number.
- Answer: `keep` = `no` when the photo does not show that dish (a packaged product, another dish, a menu, a person),
  with a short `reason`; leave `keep` empty when it is right. Put your name in `reviewer` on **every** row you looked
  at, right or wrong: a row with a reviewer is a checked photo.
- Example row: `3,Q678388,Ritter Sport,sheet_037.jpg,no,packaged chocolate bar not a dish,Eva`
- Unlocks: the photos are linked to their dishes (about 203 dishes gain a photo), then the 0.8.0 release.

### Cuisine photos (done 2026-11-26)

`data/knowledge/review/cuisine_images.csv`, `verdict` `yes` or `no`: all 111 rows are answered.

## After 0.8.0

### Photos for the "no photo" countries (Q3, open)

- Look at: the 6 numbered pages `photos_001_numbers_1-12.jpg` to `photos_006_...` (shared by the team; made with
  `python -I scripts/dish_photos/review_photo_sources.py pages`). Each photo has a big number, its dish and its
  country.
- Fill in: `data/knowledge/review/photo_source_numbers.csv`, one row per number (65 rows, about 10 minutes).
- Answer: as for the dish photos: `keep` = `no` with a short `reason` when the photo does not show that dish; your
  name in `reviewer` on every row you looked at. `photo_check` is the automatic check's hint only.
- Unlocks: dishes of up to 27 countries gain their first photo, so those countries leave the "no photo" debt.

| Sheet | What you decide | Answer columns |
|---|---|---|
| `data/knowledge/review/cuisine_page_picks.csv` (item 38) | should this article become a dish of that country? Start with rows whose `intro_names` is "the country" | `verdict` (`add` or `skip`), `note` |
| `data/knowledge/review/country_recovery_candidates.csv` | the same, for the earlier candidates of the empty countries | `verdict`, `reviewer`, `note` |
| `data/knowledge/review/shared_dish_origins.csv` (item 32) | does the dish really come from the added country? Answer only the wrong ones; start with `first_dish_for_country` = yes | `verdict` (`drop`), `reviewer`, `note` |
| `data/knowledge/review/focus_review.csv` | is the fact right? Claude's reading is in `pre_review` | `verdict` (`keep`, `fix`, `drop`), `reviewer`, `note` |
| `data/knowledge/review/indigenous_tags.csv` (item 26) | is the tradition tag right, by [indigenous_review.md](indigenous_review.md)? | `verdict` (`keep`, `fix`, `drop`), `reviewer`, `note` |

Questions without a sheet are in [needs_human_review.md](needs_human_review.md): answer them in a pull request
comment or tell the person running the project, who records the answer with your name and the date.

## What a review never changes

Reviews decide data, not safety: allergen, diet and safety rules come from the back end and are changed only by
their own review items. Never paste a secret, a personal email or a path from your computer into a sheet.
