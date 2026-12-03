# Data Sources

Every dataset the pipeline uses, with its license and how it is accessed. The notebook (`notebooks/01_data_acquisition_EverFlavor_V3.ipynb`) downloads all of them; the exact versions of each run are recorded in `data/processed/dataset_info.json`.

**Access date:** 2026-10-03 (the last full run). Re-running the notebook updates the record.

## Recipe datasets

| Source | URL | License | Access method | Version / notes | Notebook |
|---|---|---|---|---|---|
| Food.com Recipes and User Interactions (Kaggle) | <https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions> | See the dataset page (research use) | `kagglehub` download | Dataset version 2 | 2.4.2 |
| Hugging Face: recipes-with-nutrition | <https://huggingface.co/datasets/datahiveai/recipes-with-nutrition> | See the dataset page | `datasets.load_dataset` | Revision `33ff70ba3dc1a1a77395fc477934b4ffb18a347d` | 2.4.3 |
| US Census Bureau: 2025 ZCTA Gazetteer | <https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html> | Public domain (US government work) | One download; `data/reference/houston_zcta.csv` keeps the 163 ZIP areas in the Greater Houston box (GEOID and centre) | 2025 national file, downloaded 2026-11-23 | the map (store locator) |
| CulinaryDB (Complex Systems Lab, IIIT-Delhi) | <https://cosylab.iiitd.edu.in/culinarydb/> | CC BY-NC-SA 3.0 (non-commercial, with credit) | Official zip download | `CulinaryDB.zip` as downloaded | 2.4.5 |
| Mpichi dataset (Congolese recipes, Mpichi / Likeur) | <https://github.com/Likeur/mpichi-dataset> | CC BY 4.0 (with credit: "Mpichi / Likeur", <https://mpichi.likeur.xyz>) | `data/recipes.jsonl` downloaded from the repository (photos not used: each has its own licence) | Version 1.6.0, updated 2026-11-04; read 2026-12-03 | `scripts/knowledge/mpichi_recipes.py` |
| Food.com - Recipes and Reviews (Kaggle, uploader irkaal; recipes from Food.com) | <https://www.kaggle.com/datasets/irkaal/foodcom-recipes-and-reviews> | CC0-1.0 as labelled by the uploader; Food.com's own terms not checked, so facts only (decided 2026-12-03, docs/governance/public_data_policy.md) | `kaggle datasets download`, `recipes.parquet` | Uploaded 2020-12-28; read 2026-12-03 | `scripts/knowledge/kaggle_cc0_recipes.py` |
| USDA MyPlate Kitchen (retired January 2026) | <https://web.archive.org/web/2025/https://www.myplate.gov/myplate-kitchen> | Public domain (U.S. government work, 17 U.S.C. 105); each recipe's own Source credit kept, directions only where it is federal | Internet Archive copies, read slowly once (an exception to the no-scraping rule, decided 2026-12-03) | Archived 2025 copies; read 2026-12-03 | `scripts/knowledge/myplate_recipes.py` |
| TheMealDB | <https://www.themealdb.com> | See the site's terms | Public JSON API (free test key `1`), paced requests | As collected | 2.4.6 |

The live site (`data/demo/`, public in git) carries only the recipes we may publish: Hugging Face, CulinaryDB, Mpichi,
USDA MyPlate Kitchen and the Kaggle CC0 copy of Food.com (facts only), at most 200,000 (`scripts/demo_recipes.py`). CulinaryDB's rows there stay under CC BY-NC-SA 3.0, credited to the
Complex Systems Lab, IIIT-Delhi, for non-commercial use. Notebook 01's Food.com tables (research use) and TheMealDB stay off the live site.

## Nutrition and product data

| Source | URL | License | Access method | Version / notes | Notebook |
|---|---|---|---|---|---|
| USDA FoodData Central API | <https://fdc.nal.usda.gov/api-guide.html> | Public domain (U.S. government) | REST API with a free key (`USDA_API_KEY`) | Live API | 2.4.1 |
| USDA FNDDS (survey foods), bulk download | <https://fdc.nal.usda.gov/download-datasets> | Public domain | Zip download, no key | Release 2024-10-31 | 5.8.1 |
| USDA SR Legacy, bulk download | <https://fdc.nal.usda.gov/download-datasets> | Public domain | Zip download, no key | Release 2018-04 (final) | 5.8.1 |
| USDA Table of Cooking Yields for Meat and Poultry, Release 2 (ARS) | <https://catalog.data.gov/dataset/usda-table-of-cooking-yields-for-meat-and-poultry> | CC0 1.0 | CSV download, no key (DOI 10.15482/USDA.ADC/1409031) | 2014 release, retrieved 2026-11-19 | 14, section 2 |
| USDA Table of Nutrient Retention Factors, Release 6 (ARS) | <https://catalog.data.gov/dataset/usda-table-of-nutrient-retention-factors-release-6-2007> | CC0 1.0 | CSV download, no key (DOI 10.15482/USDA.ADC/1409034) | 2007 release, retrieved 2026-11-19; 24 rows without a factor left out | 14, section 3 |
| USDA FSIS Safe Minimum Internal Temperature Chart | <https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/safe-temperature-chart> | US government work (to confirm on the saved page) | The site refuses automated reads; the page is saved by hand from a browser | **Candidate:** waiting for the saved page | 14, section 5 |
| Open Food Facts | <https://world.openfoodfacts.org> | Open Database License (ODbL) | Public API, no key, rate-limited, with a descriptive User-Agent | Live API | 2.4.4 |

## Ingredient knowledge (notebook 04)

| Source | URL | License | Access method | Version / notes | Notebook |
|---|---|---|---|---|---|
| Wikidata | <https://query.wikidata.org> | CC0 | SPARQL query service, no key; batches of 40 names, a descriptive User-Agent, every answer cached | Live, queried 2026-10-04 | 04, section 2 |
| Food.com reviews (`RAW_interactions.csv`) | <https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions> | See the dataset page (research use) | Same `kagglehub` download as the recipes | Dataset version 2 | 04, section 3 |
| USDA FoodKeeper (FSIS) | <https://catalog.data.gov/dataset/fsis-foodkeeper-data> | CC0 (public domain) | JSON download, no key; USDA's server refuses some networks (HTTP 403), so the Internet Archive's copy of the same file is used then | Archive snapshot of 2025-07-02 | 04, section 5 |

## Dish knowledge for the waiter (0.6.3, `scripts/knowledge/fetch_knowledge.py`)

| Source | URL | License | Access method | Version / notes | Notebook |
|---|---|---|---|---|---|
| Wikipedia dish lists (USA, Mexico, China, Middle East, Africa) | <https://en.wikipedia.org/wiki/List_of_African_dishes> (and the other lists named in the script) | CC BY-SA 4.0 (credit "Wikipedia contributors", link per page) | MediaWiki API `action=parse`, a descriptive User-Agent, answers cached | Which dishes are best known and their region (section headings, region columns); collected 2026-11-10 | `data/knowledge/` |
| English Wikipedia article intros | <https://en.wikipedia.org/w/api.php> | CC BY-SA 4.0 (credit and link per article, kept in each row's `sources`) | MediaWiki API `prop=extracts`, 20 titles per request, 1 s apart | Summary and fun-fact candidates (sentences as written, not yet reviewed) | `data/knowledge/` |
| Wikidata (dish facts) | <https://query.wikidata.org> | CC0 | SPARQL, 200 items per query, cached | Type check (dish, food or drink), origin, start year, ingredients, namesake, heritage listings | `data/knowledge/` |
| Wikidata (dish families) | <https://query.wikidata.org> | CC0 | SPARQL, 300 dishes or 150 families per query, cached in `data/raw/dish_families/` | "subclass of" (P279) between dishes, country of origin (P495), English Wikipedia article of each missing member; queried 2026-11-19 | notebook 15 |
| Unicode CLDR territory containment (the UN's M49 regions) | <https://github.com/unicode-org/cldr-json> | Unicode License V3 (free use with the notice "Copyright (c) 2015-2024 Unicode, Inc.", kept in `data/knowledge/atlas/regions.json`) | Two JSON files from the official repository (`scripts/knowledge/fetch_regions.py`) | CLDR 49: continent and subregion (with their M49 codes) of 253 countries and territories; retrieved 2026-12-02 | `docs/audits/global_culinary_atlas.md`, `data/reference/world_tree.csv` |

## Stores and products (notebook 03)

| Source | URL | License | Access method | Version / notes | Notebook |
|---|---|---|---|---|---|
| OpenStreetMap (Overpass API) | <https://www.openstreetmap.org/copyright> | ODbL (credit "(c) OpenStreetMap contributors") | Overpass API, no key; public servers tried in turn, every answer cached | Live, queried 2026-10-04 | 03, section 3 |
| Open Food Facts product export | <https://huggingface.co/datasets/openfoodfacts/product-database> | ODbL | `food.parquet` (7.9 GB): only the needed columns, a spread sample of 1,000 row groups (1,020,381 products) read over the network, or the whole file once downloaded | Read 2026-10-05 | 03, section 4 |
| Google Places API (New) | <https://developers.google.com/maps/documentation/places/web-service> | Google Maps Platform terms (only place IDs are stored) | API key in a request header (`GOOGLE_PLACES_API_KEY`); skipped without it | Not used yet (no key) | 03, section 2 |

## Food freshness images (notebook 05)

| Source | URL | License | Access method | Version / notes | Notebook |
|---|---|---|---|---|---|
| BananaImageBD | <https://doi.org/10.17632/ptfscwtnyz.2> | CC BY 4.0 (read from the dataset record) | Mendeley Data public API, no key; original photos only | Version 2, ripeness set (820 photos) | 05, section 2 |
| AgriFreshNET | <https://doi.org/10.17632/42m5tb7yv9> | CC BY 4.0 (read from the dataset record) | Mendeley Data public API; the dataset's own augmented copies skipped | 5,217 original photos, 8 items, fresh / semi-fresh / rotten | 05, section 2 |
| FruitNet | <https://doi.org/10.17632/b6fftwbr2v> | CC BY 4.0 (read from the dataset record) | Mendeley Data public API (the .zip; the same photos as .rar skipped) | 19,526 photos, 7 fruits, good / bad / mixed (mixed left unlabeled) | 05, section 2 |
| Multistage Fish Eyes | <https://doi.org/10.17632/67nmx3mhwh> | CC BY 4.0 (read from the dataset record) | Mendeley Data public API | 4,800 eye photos; "Highly Fresh" / "Fresh" / "Not Fresh" read as fresh / aging / spoiled (team rule) | 05, section 2 |
| Freshness of the Fish Eyes | <https://doi.org/10.17632/xzyx7pbr3w> | CC BY 4.0 (read from the dataset record) | Mendeley Data; loose photos, each saved in its Mendeley folder ("Chanos Chanos - Fresh") so the label stays readable | 4,390 eye photos, 8 species (read as milkfish, tilapia, mackerel, goatfish, croaker, threadfin), "Highly Fresh" / "Fresh" / "Not Fresh" read as fresh / aging / spoiled, as for Multistage Fish Eyes | 05, section 2 |
| DaFiF | <https://doi.org/10.17632/vx4ptwk3pb> | CC BY 4.0 (read from the dataset record) | Mendeley Data; labels in a separate file | Not downloaded yet (needs a label reader) | 05, section 2 |
| MeatScan | <https://zenodo.org/records/16764338> | CC BY 4.0 (read from the Zenodo record) | Zenodo API, one 25 GB .rar unpacked with the system's extractor (Windows: its own tar.exe) | 10,561 beef photos, fresh / spoiled ("CowMeat" read as beef); 439 files of zero bytes in Spoiled_CowMeat are skipped. Opt-in in notebook 05 (`DOWNLOAD_MEATSCAN`): about 50 GB free while it unpacks | 05, section 2 |
| Roboflow meat and bread mold | See notebook 05, section 2 | To confirm on the data records | Needs a Roboflow account | Not downloaded | 05, section 2 |

## Climate and season (notebook 08)

| Source | URL | License | Access method | Status |
|---|---|---|---|---|
| Our World in Data: GHG emissions per kg of food (Poore & Nemecek 2018) | <https://ourworldindata.org/grapher/ghg-per-kg-poore> | CC BY | CSV download, no key | Planned |
| AGRIBALYSE 3.2 (ADEME) | <https://doc.agribalyse.fr/documentation-en/agribalyse-data/data-access> | Etalab Open License (credit the source and date) | CSV download, no key | Planned |
| USDA ERS Livestock and Meat Domestic Data (monthly slaughter by species, 1944 on) | <https://www.ers.usda.gov/data-products/livestock-and-meat-domestic-data> | US government work (public domain) | Machine-readable zip (about 1 MB), no key | **Used:** meat supply season (section 3b) |
| Open-Meteo historical weather (ERA5 reanalysis), daily 2015-2024 | <https://open-meteo.com/en/docs/historical-weather-api> | CC BY 4.0; free for non-commercial use (credit Open-Meteo) | API, no key; about one region of 10 years per minute | **Used:** pasture season (section 3b) |
| Foodland Ontario Availability Guide | <https://data.ontario.ca/dataset/foodland-ontario-fruits-and-vegetables-availability-guide> | Open Government Licence - Ontario | XLSX, no key | Candidate: produce months (section 3) |
| NOAA Fisheries species pages (FishWatch's former profiles) | <https://www.fisheries.noaa.gov/species-directory> | US government work | Web pages (crawling allowed) | Candidate: seafood availability (section 3) |
| USDA SNAP-Ed Seasonal Produce Guide | <https://wicworks.fns.usda.gov/resources/snap-ed-seasonal-produce-guide> | Not stated: to confirm | Web pages | Candidate |

## Planned or optional

| Source | URL | License | Access method | Status |
|---|---|---|---|---|
| "Wooden Spatula" photo (Nordwood Themes, StockSnap): the photo idea behind the "no photo yet" picture | <https://stocksnap.io/photo/wooden-spatula-QSUFZLT8SV> | CC0 1.0 (Openverse, checked 2026-10-26) | One download, cropped and resized to `design/pixel-art/archive/no-photo_2026-10-26/photo_stocksnap_cc0_small.png` | 2026-10-26; the app now shows pixel art from med27-coder's Gemini concept of it (`assets/no_photo_skillet.png`) |
| Wikimedia Commons (via Wikidata P18 and the Commons search API): "a photo of this dish in general" for recipes with no photo | <https://commons.wikimedia.org> | Free licences only: CC0, public domain, CC BY, CC BY-SA (any version); every photo keeps its author and licence credit | `scripts/dish_photos/fetch_dish_photos.py`: Wikidata dish matches, then Commons searches for the commonest photo-less dish names; 1 request a second, a descriptive User-Agent, everything cached; a CLIP check (search cutoff 0.06) and a hand review (`data/reference/dish_photo_review.csv`) | 3,327 photos for 48,172 recipes (2026-10-27, 6 search rounds) |
| Food.com - Recipes and Reviews (irkaal, Kaggle) | <https://www.kaggle.com/datasets/irkaal/foodcom-recipes-and-reviews> | CC0: Public Domain (Kaggle API, checked 2026-10-25) | `kagglehub` download of `recipes.parquet` only | Notebook 10, run 2026-10-25 (links); photo download started 2026-10-26; `scripts/recipe_details.py` (times, servings, extra nutrition), 2026-11-11 (dataset updated 2020-12-28) |
| RecipeDB (CoSyLab) | <https://cosylab.iiitd.edu.in/recipedb/> | CC BY-NC-SA 3.0 | API key from the CoSyLab team | Optional, not used yet (2.4.7) |
| Wikibooks Cookbook (official Wikimedia dump) | <https://dumps.wikimedia.org/enwikibooks/> | CC BY-SA 4.0 (credit: Wikibooks contributors and the page link) | The `pages-articles` dump downloaded by hand into `data/raw/wikibooks/` (git-ignored); `scripts/knowledge/wikibooks_cookbook.py` | Dump of 2026-12-01. Review item 44 answered (med27-coder, 2026-12-03): 334 recipes matched to 289 atlas dishes are shown as written with their credit (`data/knowledge/wikibooks_recipes.jsonl`) |
| FDA: Safe Food Handling | <https://www.fda.gov/food/buy-store-serve-safe-food/safe-food-handling> | Public domain (US government work) | Read by hand; the safe minimum internal temperatures in `data/reference/safe_temperatures.csv` | Page content current as of 2024-03-05, read 2026-12-03; used by `src/everflavor/doneness.py` |
| Internet Archive (Wayback Machine) | <https://archive.org/help/wayback_api.php> | Copies of the original pages (their own licence) | The availability API, one request per gone link; `data/reference/link_fixes.csv` | Read 2026-12-03; replaces gone recipe links |

No website is scraped directly, and nothing behind a login is collected.
