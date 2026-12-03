# Audits

Read-only reports on the data: what we have, how it links up and where the gaps are. An audit changes nothing in
the app; any change it suggests is a separate step with its own tests and, where it is a judgment, a policy.

| Report | What it answers |
|---|---|
| [recipe_dish_linking.md](recipe_dish_linking.md) | How many recipes the app links to a dish, where the match fails, rule L1 (a dish named before a kind of dish is its flavour; every change in [dish_link_review.csv](dish_link_review.csv)), and every recipe as a Food Graph node |
| [coverage_world.md](coverage_world.md) | Which countries and zones are covered, over- and under-represented, the priority tiers, and where 500 new dishes would come from |
| [coverage_europe.md](coverage_europe.md), [asia](coverage_asia.md), [africa](coverage_africa.md), [americas](coverage_americas.md), [oceania](coverage_oceania.md), [middle_east](coverage_middle_east.md) | Country by country: dishes, families, variants, recipes, what is missing |
| [dish_family_gap_report.md](dish_family_gap_report.md) | Which dish families are weakly covered |
| [variant_gap_report.md](variant_gap_report.md) | Which families' missing versions would add the most |
| [culinary_regions.md](culinary_regions.md) | Regions below a country, and indigenous foodways |
| [recipe_debt.md](recipe_debt.md) | Recipe completion phase 0: per atlas dish, whether one linked recipe has ingredients, measurements, steps, servings, a source time and a link (review item 44) |
| [wikibooks_cookbook.md](wikibooks_cookbook.md) | Review item 44 evidence: what the official Wikibooks Cookbook dump (CC BY-SA) could add to our recipes: measured pages, steps, servings, times, temperatures, matches to atlas dishes, pages that contradict themselves. Nothing adopted |
| [walter_recipe_gap_report.md](walter_recipe_gap_report.md) | Walter's recipe knowledge: per atlas dish, can he answer from sourced data the ingredients, how much of each, servings, how long, variations, similar dishes and the region that cooks it; the countries he knows least about and the queue to fill |
| [recipe_provenance.md](recipe_provenance.md) | Every recipe's source, licence, evidence tier, review status and own link (per source in `data/reference/recipe_sources.csv`); the temperatures the steps state, and how many meat, poultry, fish or egg recipes give a doneness temperature |
| [link_check.md](link_check.md) | Link accuracy: every atlas dish's main Wikipedia link (through the API) and a random sample of recipe links per source, status only; gone, refused, redirected away and redirects to judge |
| [recipe_quality.md](recipe_quality.md) | What each recipe has and lacks (steps, servings, time, nutrition, country, photo, link), by source |
| [graph_assets.md](graph_assets.md) | The waiter's context, discovery paths and map preparation read off the Food Graph |
| [dish_completeness_report.md](dish_completeness_report.md) | Rich, fair and thin dishes today, how many move up once the approved images are fetched, and what keeps the rest from rich |
| [approved_photos_check.md](approved_photos_check.md) | The approved photos fetched: how many pass the photo check, a check by eye, and the next steps |
| [dish_quality_report.md](dish_quality_report.md) | The completeness score (0-100) of every dish and what fills each gap |
| [image_coverage_report.md](image_coverage_report.md) | The best image each dish can show, its licence and credit, what to fetch next, and the images approved for collection (`approved_image_queue.json`) |
| [walter_coverage_report.md](walter_coverage_report.md) | What the waiter can tell about each dish, and what a person has checked |
| [map_validation_report.md](map_validation_report.md) | Which dishes and recipes the map can place in the pilot area |
| [taxonomy_coverage_report.md](taxonomy_coverage_report.md) | Which nodes of the place tree hold dishes and recipes |
| [taxonomy_validation_report.md](taxonomy_validation_report.md) | The place tree checked against the UN regions, and the culinary regions below a country with what they hold |
| [country_coverage_report.md](country_coverage_report.md), [culinary_region_coverage_report.md](culinary_region_coverage_report.md) | Coverage next to depth, by country and by region |
| [global_culinary_atlas.md](global_culinary_atlas.md) | Coverage by the UN's world regions (CLDR): a score per continent and subregion, the gaps, up to 500 next dishes per continent, missing versions and the review queue |
| [world_culinary_coverage.md](world_culinary_coverage.md) | **The headline metric:** how well each country's food tradition is represented (levels 1-3), by continent and subregion, and Africa country by country |
| [enrichment_impact.md](enrichment_impact.md) | Did the fetches improve the atlas? Before and after: coverage, countries, country pages, stories, families, origins, Indigenous tags (also writes `data/knowledge/atlas/atlas_metrics.json` and the README's Atlas progress block) |
| [region_knowledge.md](region_knowledge.md) | One knowledge page per food region of the place tree (`data/knowledge/atlas/regions/`): countries, coverage, representative dishes, families, Indigenous traditions |
| [country_representation.md](country_representation.md) | Three scores per country: coverage (a dish), representation (depth, families, stories, regions) and enrichment (origins, variants, related dishes, Walter's lines); the weak and uncovered countries are the next sprint's targets |
| [country_counts.md](country_counts.md) | How many countries we cover by two counts: ours (CLDR, 100,000 people or more) and the usual 195 UN member and observer states; where they differ, which UN members have no dish, and how the count grew sprint by sprint |
| [empty_country_backlog.md](empty_country_backlog.md) | The UN member states with no dish: their cuisine page, category and Wikidata dishes, why nothing was kept, and what to try next, easiest first (sprint 5) |
| [multi_origin_dishes.md](multi_origin_dishes.md) | The multi-origin dish policy at work: dishes that count for several countries, the countries that got their first dish that way; drops in `data/knowledge/review/shared_dish_origins.csv` |
| [country_recovery_candidates.md](country_recovery_candidates.md) | Campaign A, the UN members still empty: dishes their cuisine pages link that the atlas holds elsewhere, and whether the dish's intro names the country |
| [story_recovery_report.md](story_recovery_report.md) | Q2: the countries with no dish story and the sourced material that could give them one (item 34) |
| [family_recovery_backlog.md](family_recovery_backlog.md) | Q4: the countries with no dish family and the families their dishes' intros name |
| [wikidata_culinary_regions.md](wikidata_culinary_regions.md) | The Wikidata culinary regions approved under review item 33: linked, provisional or for a person |
| [regional_source_research.md](regional_source_research.md) | Q1 phase 0: free sources for food regions within countries, their licences, and how far Wikidata and the countries' own cuisine pages reach (items 33, 41) |
| [story_source_research.md](story_source_research.md) | Q2b phase 0: history sections in the French, Spanish, Portuguese and German articles of the story-less countries' dishes (item 41) |
| [photo_source_research.md](photo_source_research.md) | Q3 image completion phase 0: Commons photos for the "no photo" countries' dishes, from the Wikipedia lead image or Commons category, queued for a person to check |
| [version_source_research.md](version_source_research.md) | Walter debt phase 0: dishes whose own Wikipedia article has a Variations-type section, for Walter's "its versions" (item 42) |
| [empty_country_packets.md](empty_country_packets.md) | Campaign A's evidence: each dish Wikidata gives an empty country, where the atlas has it now, which pages put it there; verdicts in `data/knowledge/review/empty_country_packets.csv` (item 32) |
| [cuisine_page_picks.md](cuisine_page_picks.md) | Campaign G's pick sheets: every dish or food article the cuisine pages of the UN members without a dish link, with its first sentence, Wikidata origin and whether its intro names the country; verdicts in `data/knowledge/review/cuisine_page_picks.csv` (item 38) |
| [curator_handoff.md](curator_handoff.md) | Read first in a new session: what improved and regressed since the last run, what is blocked, what needs a person, what is next |
| [campaign_scoreboard.md](campaign_scoreboard.md) | Every campaign's number now, next target, gap and blocker, and whether the debt-first rule applies |
| [release_readiness.md](release_readiness.md) | The 0.8 / 0.9 / 1.0 gates: done, waiting on a person, open for Claude |
| [atlas_health.md](atlas_health.md) | Every run: the five measures, the atlas debt per country and region (one dish, no photo, no story, no family, no culinary region, weak Walter), and 0.8 / 0.9 / 1.0 release readiness |
| [review_impact.md](review_impact.md) | Every open person decision with what it unblocks (release gates, coverage, Walter, images, region pages), in a suggested order |
| [walter_five_questions.md](walter_five_questions.md) | Can Walter answer what a dish is, where it is from, why it matters, similar dishes and its versions; the most seen dishes with a gap first; a Walter coverage score (0 to 5) per country, weakest first |
| [sprints/](sprints/) | One impact report per atlas sprint (`enrichment_impact.py --sprint N`): coverage, representation, enrichment and preservation, before and after |
| [continent_coverage_report.md](continent_coverage_report.md) | The atlas by continent: its subregions, countries with recipes but no dish page, missing versions, the backlog by status |
| [food_graph_validation_report.md](food_graph_validation_report.md) | The Food Graph's links checked: orphans, cycles, places that do not reach World, origins the tree lacks, dishes with more than one valid place |
| [dish_enrichment_queues.md](dish_enrichment_queues.md) | The rich-dish upgrade queue (lowest effort first) and what the waiter is missing per dish |
| [publishing_rules.md](publishing_rules.md) | The rules and approval states every new dish must pass (proposed) |

The coverage reports and `data/knowledge/coverage/` are written by `scripts/knowledge/coverage_audit.py`
(countries from `scripts/knowledge/fetch_countries.py`, Wikidata). Rerun it after the data changes. The quality
sprint's reports come from `media_audit.py` (with `fetch_image_candidates.py`) and `quality_reports.py`; run
`media_audit.py`, then `quality_reports.py`, then `media_audit.py` again (its priority list reads the scores).
After notebook 01 rewrites the recipe tables, run them all in this order: `recipe_quality_audit.py`,
`recipe_dish_links.py`, `recipe_graph.py`, `coverage_audit.py`, `atlas_audit.py`, `graph_assets.py`, then the
three above, then `image_queue.py`, `completeness_report.py`, `taxonomy_validation.py`, `enrichment_queues.py`, `graph_validation.py`, `continent_report.py` and `culinary_coverage.py`. The atlas reads its regions from `data/knowledge/atlas/regions.json` (`fetch_regions.py`, once).
