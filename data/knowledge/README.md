# Dish knowledge (the waiter's notebook)

Facts the waiter may tell, collected from open sources, never invented (for the waiter, planned for 0.6.3).

- `dishes.jsonl`: one dish or food per line (2026-11-23: 5,967; 3,863 dishes, the rest foods and drinks, from 165 countries;
  3,432 with fun-fact candidates and 2,757 with story sentences; on 2026-11-11, 11,044 facts shown first and 9,035
  "more"), built by
  `scripts/knowledge/fetch_knowledge.py`. It starts with what
  the app shows: the 54 countries in its Country list and its 22 regions (other countries later).
- `dish_families.json`: which dishes belong together (notebook 15, Wikidata "subclass of", CC0): families,
  categories by main ingredient and groupings, each with its members (QID, name, country, whether EverFlavor has
  it, its English Wikipedia article). The Food Graph (`everflavor.domain.FoodGraph`) and the dish page read it.
- `dish_recipe_counts.json`: how many of our recipes the app links to each dish (`waiter.Knowledge.find` on the
  cleaned dish name), by source and by how the name matched, and the dishes with no recipe; counts only, from
  `scripts/knowledge/recipe_dish_links.py` (2026-11-22, with rule L1: 77,560 of 291,755 recipes; see
  `docs/audits/recipe_dish_linking.md`).
- `atlas/`: the Global Culinary Atlas audit (`scripts/knowledge/atlas_audit.py`): `regions.json` (the UN's M49
  regions from Unicode CLDR, Unicode License V3), `coverage_scores.json` per continent, subregion and country,
  `missing_regions.json`, `missing_variants.json`, `regional_expansion_backlog.json`,
  `publication_review_queue.json` and one `<Continent>_Next_500.json` each (ready dishes only, for a person to
  approve; nothing is published).
- `recipe_graph_counts.json`: every recipe as a Food Graph node and the edge it gets (`recipe_of`, `named_for`,
  `recipe_from` its place, or none), by source and by place; counts only, from `scripts/knowledge/recipe_graph.py`.
- `walter_context.json`, `discovery_paths.json`, `map_prep.json`: read off the Food Graph by
  `scripts/knowledge/graph_assets.py` for features not built yet: the waiter's fixed-template lines per dish,
  the next 8 dishes to try with their reasons and evidence, and per country the map's cuisine tag (see
  `docs/audits/graph_assets.md`).
- `recipe_quality.json`: what the recipes have and lack, by source (counts only), from
  `scripts/knowledge/recipe_quality_audit.py` (`docs/audits/recipe_quality.md`).
- `mpichi_recipes.parquet`, `myplate_recipes.parquet`, `foodcom_cc0_recipes.parquet`: recipe collections that
  notebook 01 does not read, with notebook 01's columns and flags, which `scripts/demo_recipes.py` adds to the live
  site's data (2026-12-03). Mpichi: 157 Congolese recipes, CC BY 4.0 (`scripts/knowledge/mpichi_recipes.py`).
  USDA MyPlate Kitchen: public domain, read from the Internet Archive (`scripts/knowledge/myplate_recipes.py`).
  Food.com from the Kaggle set labelled CC0: 124,968 recipes, facts only, no instructions
  (`scripts/knowledge/kaggle_cc0_recipes.py`). Sources and decisions: `docs/sources.md`,
  `docs/governance/public_data_policy.md`.
- `recipe_geo_links.parquet`: each live recipe's links to the atlas (zone, region, country) with the evidence
  for each, its source's labels and any conflict, from `scripts/knowledge/recipe_connections.py` with the label
  table `data/reference/cuisine_labels.csv` (2026-12-03). Mapping only: no country is inferred. Counts in
  `quality/recipe_connections.json` (`docs/audits/recipe_connections.md`).
- `quality/recipe_debt.json`: recipe debt per atlas dish (recipe completion, phase 0): the gaps of its best linked
  recipe (ingredients, measurements, steps, servings, source time, source link), from
  `scripts/knowledge/recipe_debt.py` (`docs/audits/recipe_debt.md`). Counts and dish ids only, no recipe text.
- `media/cuisine_image_queue.json`: per country, the photo Wikidata names for its cuisine article and whether its
  Commons file passes the photo rules (`cuisine_images.py`; nothing downloaded); the app shows one, labelled "a photo
  of Kenyan cuisine, not this dish", only after a person's `keep` in `review/cuisine_images.csv`.
- `media/`: the dish image audit (`scripts/knowledge/media_audit.py`): per dish the best image level (its recipe's
  photo, a Commons photo of the dish, a version or the family, else the app's placeholder), licence and credit
  checks, coverage by country and zone, missing images and the fetch priority; `wikidata_images.json` lists the
  Commons files Wikidata names for our dishes (`fetch_image_candidates.py`; nothing downloaded);
  `approved_image_queue.json` the ones that pass the photo pipeline's licence, credit and size rules, with
  `commons_meta.json` their Commons file information (`image_queue.py`; nothing downloaded).
- `quality/`: the quality sprint (`scripts/knowledge/quality_reports.py`): the completeness score per dish, the
  waiter's coverage, map validation, taxonomy, country and region depth, and `publication_queue.json` (the
  backlog checked again); `taxonomy_validation.json`, the place tree against the UN regions
  (`taxonomy_validation.py`); `rich_dish_upgrade_queue.json` and `walter_enrichment_queue.json`, the work queues
  (`enrichment_queues.py`); `atlas/culinary_coverage.json`, world culinary coverage per country (`culinary_coverage.py`);
  `food_graph_validation.json`, the graph's links checked (`graph_validation.py`); `atlas/atlas_metrics.json`, the
  atlas KPIs (coverage, representation, enrichment, preservation, recovery; `enrichment_impact.py`);
  `atlas/indigenous_traditions.json`, the Indigenous traditions and their tagged foods, all unreviewed
  (`culinary_coverage.py`, rubric in `docs/governance/indigenous_review.md`); `atlas/regions/`, one knowledge page
  per food region (`region_pages.py`); `atlas/country_scores.json`, three scores per country: coverage,
  representation and enrichment, and the weak and uncovered countries (`country_scores.py`).
- `countries.json`: the world's countries and territories (Wikidata, CC0: ISO code, continent, population), from
  `scripts/knowledge/fetch_countries.py`, for the coverage audit.
- `coverage/`: the coverage audit (`scripts/knowledge/coverage_audit.py`; reports in `docs/audits/`): coverage by
  country and culinary region, the families and variants we lack, the missing countries and regions, the expansion
  backlog (every Wikidata family member we do not have, with its sources and approval state: ready, needs review,
  blocked) and `next_500.json`. `wikidata_types.json` (from `fetch_backlog_types.py`) says which candidates are
  brands or events, which are blocked. Nothing in it is shown by the app.
- Regions: China by region and province (16 cuisine pages: the Eight Great Traditions, Beijing, Shanghai, Hong
  Kong, Yunnan, Xinjiang, the Northeast, Hakka, Teochew; 282 Chinese entries); Mexico by state (its region pages
  are prose, so a dish gets the state its own intro or Wikidata origin names first: 45 dishes, such as Al pastor in
  Puebla and Torta ahogada in Jalisco).
- Fields: `name`, `country`, `region` (when a region page lists it), `kind` (dish, or food or drink), `sections`
  and `regions` (headings and region columns of the Wikipedia list it came from), `summary`,
  `fun_fact_candidates`, Wikidata facts (`origin`, `inception`, `parts`, `made_from`, `named_after`, `heritage`,
  `inventor`, `created_in`, `based_on`, `not_to_confuse`),
  `learn_more`, `sources`, `reviewed`.
- `learn_more`: where to read more, by interest level, so the waiter offers what fits the user's settings:
  `quick` (the dish's Wikipedia article), `more` (its cuisine or region page: history and related dishes),
  `deep` (books on Open Library, UNESCO when the dish is listed there, all recorded facts on Wikidata).
- `fun_fact_candidates` are sentences copied from Wikipedia intros that look like facts (dates, names, stories);
  `story_candidates` the same from each article's History, Origin, Etymology and Culture sections (`--stories`).
- `dishes/`: the readable knowledge notebook, one page per country (notebook 11). Its facts are sorted by
  topic (inspiration, origin, culture, history, about): three from different topics come first, the rest are
  "more fun facts" for a user who asks for more, before the links. Wikidata facts become short lines ("comes
  from Mexico", "named after ...") credited to Wikidata.
  They are **not reviewed** (`reviewed: false`): they get tidied in the knowledge notebook before the app shows
  them, and each keeps its source. Tidying never shows a fact that needs a missing sentence ("She has operated
  the restaurant ...") or is unsuitable (a murder film), and ranks facts that may not be about the dish last.
- `review/focus_review.csv`: the review sheet for 65 of the focus areas' best-documented dishes (USA, Mexico,
  China, Middle East, Africa; 260 rows: summary and the first three facts), from
  `scripts/knowledge/review_sheet.py`. `warnings` are automatic, `pre_review` is Claude's reading (2026-11-11:
  6 drops and 5 fixes suggested, 10 to check), and `verdict` / `reviewer` / `note` are for a person: `keep`,
  `fix` or `drop`. Walter never says a fact marked `drop`. Rerunning the script keeps what people wrote.
- `review/indigenous_tags.csv`: every Indigenous tradition tag (30 tags on 29 foods, 2026-11-23) with its source, for a
  person's `verdict` (`keep`, `fix` or `drop`) by the rubric in `docs/governance/indigenous_review.md`, with their
  name in `reviewer`. `culinary_coverage.py` rewrites it on every run and keeps what people wrote; a tag counts as
  reviewed in `atlas/indigenous_traditions.json` only with `keep` and a name. The app shows no tag yet.
- `review/focus_review_priority.csv`: the fact review sheet's rows in a suggested order, the most seen first (recipes
  linked to the dish, and what Walter shows first), from `scripts/knowledge/review_priority.py`; verdicts still go
  in `focus_review.csv`.
- `review/shared_dish_origins.csv`: every country a dish counts for beyond its listing country, by Wikidata's
  origin (the multi-origin dish policy, `scripts/knowledge/dish_origins.py`); a person writes `drop` in `verdict`
  with their name in `reviewer` to stop a country counting. Verdicts are kept on rerun.
- `review/country_recovery_candidates.csv`: campaign A's candidates for the UN members still empty; a person
  writes `add` or `no` in `verdict` (kept on rerun). `quality/story_recovery_queue.json`,
  `quality/family_recovery_queue.json` and `atlas/regional_source_candidates.json`: the Q2, Q4 and Q1 queues;
  `quality/story_source_candidates.json`: Q2b, other-language history sections (headings only, item 41);
  `quality/version_source_candidates.json`: Walter debt, Variations-type sections of the dish's own article (item 42);
  `media/photo_source_candidates.json`: Q3, Commons photos for the "no photo" countries' dishes from the dish's
  Wikipedia lead image or Commons category (`scripts/knowledge/photo_sources.py`), queued for a person to check.
- `dish_versions.json`: review item 42 applied: 694 dishes' versions in their Wikipedia article's own words, with
  credit (`scripts/knowledge/version_sources.py`); the dish page and Walter's coverage use it.
- `review/empty_country_packets.csv`: campaign A's dishes for the six empty UN members whose dishes Wikidata
  knows, with where the atlas has each now; a person writes `verdict` (move, keep or both) and `note`, kept on
  rerun (`scripts/knowledge/empty_country_packets.py`, review item 32).
- `review/dish_photo_numbers.csv`: the dish photo review (0.8.0), one row per numbered photo of the passed contact
  sheets (`fetch_approved.py numbered`); a person writes `keep` no and a `reason` for a wrong photo and their name in
  `reviewer` on every row checked. Answers are kept on rerun; see `docs/governance/how_to_review.md`.
- `review/photo_source_numbers.csv`: the Q3 photo review, one row per numbered photo for the "no photo" countries
  (`scripts/dish_photos/review_photo_sources.py pages`, from Wikimedia Commons); answered like
  `dish_photo_numbers.csv`, with `photo_check` as the automatic check's hint only.
- `review/cuisine_page_picks.csv`: campaign G's pick sheets, the dish and food articles the cuisine pages of the
  UN members without a dish link, with Wikidata's origin and whether the intro names the country; a person writes
  `verdict` (add or skip) and `note`, kept on rerun (`scripts/knowledge/cuisine_page_picks.py`, review item 38).
- `atlas/atlas_debt.json`: per country with a dish, its atlas debt (one point per gap) and the gaps, from
  `scripts/knowledge/atlas_health.py`.
- `atlas/atlas_health_history.jsonl`: one snapshot per day of the atlas debt and coverage, so each handoff can
  say what improved or regressed.
- `quality/walter_country_scores.json`: per country, the average of Walter's five questions its dishes answer
  (`scripts/knowledge/walter_gaps.py`).
- `review/cuisine_images.csv` is sorted by a first risk check (`risk`: likely wrong, needs a look, probably right,
  with the reason): never a decision, only the order to look in.
- `review/origin_elsewhere.csv`: dishes a country's Wikipedia list names but whose Wikidata origin is elsewhere
  (130, such as Baguette under the United States): their country needs a person's check.

## Licence and credit

- Wikipedia text is CC BY-SA 4.0: whoever shows it credits "Wikipedia contributors" with the article link (each
  row's `sources`), and changed text stays under CC BY-SA. Wikidata facts are CC0.
- Rerun the script to refresh; its raw answers are cached in `data/raw/knowledge_cache/` (not in git).
