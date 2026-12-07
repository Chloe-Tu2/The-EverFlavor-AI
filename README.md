# EverFlavor AI

![EverFlavor (beta): recipes that fit what you can eat, checked ingredient by ingredient. Walter and Nathalie, the waiters, stand on a tiled kitchen floor with four of the kitchens' chefs: Classic, Chinese, Middle Eastern and Moroccan.](docs/art/banner.png)

### Multi-Agent Diet & Discovery System

*A conversational multi-agent AI that helps users cook authentic global recipes within their calorie limits, dietary restrictions and ingredient availability, and then finds the nearest specialty supermarket.*

![Version](https://img.shields.io/badge/version-0.8.0%20beta-success)
![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B?logo=streamlit&logoColor=white)
![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-FF6B35)
![Ollama](https://img.shields.io/badge/Ollama-Local%20AI%20(llama3.2)-000000?logo=ollama&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Baseline%20Model-F7931E?logo=scikit-learn&logoColor=white)
![Hugging Face](https://img.shields.io/badge/Hugging%20Face-Datasets-FFD21E?logo=huggingface&logoColor=black)
![Kaggle](https://img.shields.io/badge/Kaggle-Data%20Source-20BEFF?logo=Kaggle&logoColor=white)
![Google Colab](https://img.shields.io/badge/Colab-Supported-F9AB00?logo=googlecolab&logoColor=white)
![Parquet](https://img.shields.io/badge/Data-Parquet-orange)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![ITAI2277](https://img.shields.io/badge/ITAI%202277-Capstone%20Project-blueviolet)

<div align="center">

<img src="docs/art/ramen.svg" alt="A bowl of ramen drawn with code, above the words EverFlavor AI" width="480">

<sub>Drawn with code: <a href="docs/art/ramen.py">docs/art/ramen.py</a> (run it to see it in color in your terminal)</sub>

**Team EverGlow** · ITAI 2277 Capstone

[At a glance](#at-a-glance) · [Where we are](#where-we-are-2026-11-30) · [Overview](#overview) · [The App](#the-app-everflavor-kitchen-front-end) · [Architecture](#architecture) · [Data Sources](#data-sources) · [Current Status](#current-status) · [Running the Notebook](#running-the-notebook) · [Using the Shared Code](#using-the-shared-code) · [Project Structure](#project-structure)

</div>

---

## At a glance

**Try it live:** [EverFlavor Kitchen](https://everflavor-ai-kitchen.streamlit.app/?theme=Mediterranean&hour=Evening&cook=Woman&use_clock=0&follow_cuisine=0&walter=Personal+Concierge&tone=Fun&retell=0&waiter=Walter)
(free, no sign-up; beta). **Final presentation:** [slides](docs/presentation/README.md) (PowerPoint and PDF).

What the app checks for you, 78 rules in all (`src/everflavor/restrictions.py`):

| Kind | How many | Examples |
|---|---:|---|
| Allergies | 13 | peanuts, tree nuts, shellfish, fish, eggs, milk, soy, wheat and gluten, sesame, mustard, celery, lupin, buckwheat |
| Religious practices | 10 | halal-friendly and kosher-friendly ingredients, no beef (Hindu), Jain, Vaishnava, Buddhist vegetarian, Adventist, Latter-day Saint, Orthodox fasting, Ital |
| Ethical diets | 4 | vegetarian, vegan, pescatarian, lacto-vegetarian |
| Medical screens | 9 | celiac disease, alpha-gal syndrome, G6PD deficiency, gout, MAOI medicines, pregnancy, high blood pressure, diabetes, IBS |
| Personal and cultural rules | 26 | no alcohol, no pork, no gelatin, no honey, no raw fish or meat... |
| How it's cooked | 8 | no fried, grilled, smoked, fermented or raw food... |
| Sensitivities | 5 | lactose, caffeine, sulfites, nightshades, garlic and onions |
| Goals | 3 | low carb, lower sodium, high protein |

The allergen word lists follow the food-allergen rules of the US, the EU and UK, Canada, Australia and New
Zealand, Japan and South Korea, and catch hidden allergens (Worcestershire sauce has fish). Diet labels say
"-friendly ingredients": they read the ingredients, they are not a certification. Medical screens are screens, not
advice. Results that pass are ordered by how well they match, then by a documented Recipe Quality Score
(photo, completeness, source, mapping), shown on each card ([recipe_ranking.md](docs/architecture/recipe_ranking.md)). The live site has about 198,000 recipes from open sources, each with its source credited
([docs/sources.md](docs/sources.md)).

- **What it is:** a recipe and food-discovery app that only suggests what you can eat. Every recipe is checked
  ingredient by ingredient against your allergies, religious and ethical diet and calorie goal, then linked to
  the dish it is, where that dish comes from, and the kinds of shop nearby that likely stock its ingredients.
- **How it is different:** safety decisions come from rules in the back end, never from an AI model, and every
  fact about a dish comes from a cited source (Wikipedia, Wikidata, USDA); nothing is made up.
- **Run it** (on the small demo data, no keys needed):

  ```bash
  uv pip install -r config/requirements-app.txt   # or: pip install -r config/requirements-app.txt
  python -m streamlit run app/app.py               # opens http://localhost:8501
  ```

- **The Food Graph** (`src/everflavor/domain/food_graph.py`): one graph from World down to each recipe. Places
  (zones, regions, countries, states), dish families, 3,869 dishes and their versions, and all 291,755 recipes are
  nodes; every edge says where it comes from (Wikidata, the Food Taxonomy, the app's dish match). Discovery, the
  waiter and the map all read it.
- **The safety engine** (`src/everflavor/flags.py`, `safety.py`, `recommend.py`): allergen and diet flags from
  each ingredient line, with recorded policies for every judgment call (`docs/flag_review/`). Flags only ever add
  cautions; diet labels say "-friendly". How it decides, step by step: [docs/architecture/safety_engine.md](docs/architecture/safety_engine.md).
- **Walter, the waiter:** tells a dish's story and explains its flags from sourced notes only
  (`src/everflavor/waiter.py`); **the map:** shops that likely sell an ingredient, Greater Houston pilot.
- **Contribute:** [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) · **Roadmap:** [docs/plans/README.md](docs/plans/README.md) ·
  **Governance and security:** [GOVERNANCE.md](GOVERNANCE.md), [SECURITY.md](SECURITY.md) ·
  **Audits:** [docs/audits/](docs/audits/README.md)
- **Licence:** the code is MIT. The data keeps its own licences (some share-alike or non-commercial); see
  [docs/sources.md](docs/sources.md) and [docs/governance/license_compliance.md](docs/governance/license_compliance.md).

## Where we are (2026-11-30)

- **Version:** **0.8.0 beta, Atlas Foundations**, is released (2026-11-30): every release condition met, the
  last one the team's review of all 1,147 staged dish photos (Eva and Chloe). Next is **0.9.0, Atlas Experience**;
  its conditions and progress: [docs/audits/release_readiness.md](docs/audits/release_readiness.md).
- **Where to start reading:** the [planner](docs/plans/README.md) (what is done, in review and next) and the
  [curator handoff](docs/audits/curator_handoff.md) (the atlas's health and its next campaign).

What 0.8.0 brought (since 0.7.2):

| Area | What is done |
|---|---|
| The atlas | 163 of 193 UN member states have a dish; world culinary coverage (depth) 70.7%. All three 1.0 coverage targets are met: world 60% or more, Africa 50% or more, Oceania 35% or more. The landing page shows breadth and depth (review item 21) |
| Governance | Review items 21 to 41 logged; every answered one applied and recorded with who decided (`data/reference/dish_decisions.csv`); an atlas debt score per country, campaign boards and evidence tiers ([docs/governance/](docs/governance/README.md)) |
| Reviews by the team | Cuisine photos done: all 111 checked by Eva and med27-coder, 86 kept, each with a free licence and a named author. A review guide for every sheet, one set of answer words read the same way by every script, and the dish photo review split into numbered rows the team can share |
| Photos | Dish photos reviewed by Eva and Chloe (1,087 kept, 60 turned down with a reason) and linked: 198 dishes give a free, credited photo to 458 recipes that had none |
| Speed and memory | Check my recipe reads a saved 1 MB weights table instead of parsing the USDA zip: peak memory 2.1 GB to 1.1 GB, the first check 5 s to 1 s |
| Running elsewhere | A start-up check says which data the app runs on and names any missing file (Settings > Data on this computer); `scripts/data_pack.py` packs, verifies and unpacks the data for the team's own computers (below) |
| Research for later campaigns | Regional sources (Q1) and story sources in other languages (Q2b, item 41) measured; both wait on a person's choice |
| On a branch, for the team | The **Fresh check** tab (pull request 84): take or upload a photo of a fruit, a vegetable or a fish eye and see how fresh it looks, from notebook 05's models, with a check that the photo shows that food; never says food is safe, the photo is never saved |

What comes next: **0.9.0**, Atlas Experience (region pages
in the app, Walter's five questions, chat with the chef after its red-team tests); **1.0.0**, Culinary Atlas (the
final presentation, and a hosting decision: where the app runs and which data it may show); **2.0.0**, accounts
and sharing (email accounts through a proven sign-in service, planned, not built).

## Recipe connections: the model

EverFlavor is a source-backed culinary atlas with recipes attached, not a recipe dump. Every recipe is connected
up this chain:

```text
World -> Zone -> Region -> Country -> Cuisine -> Dish -> Recipe
```

**Principles** (foundation brief, med27-coder, 2026-12-03):

- **Source-backed:** a link comes from what a source says (a country it gives, a cuisine label it uses), mapped by
  a reviewed table ([data/reference/cuisine_labels.csv](data/reference/cuisine_labels.csv)).
- **No guessing:** a regional label ("nordic", "caribbean") links a recipe to an atlas region, never to a country;
  countries from a model are kept for review and not counted, and a country from a title word is rejected
  (review item 45).
- **Conflicts kept:** when labels disagree, both are recorded and nothing is chosen.
- **Provenance:** every link says which evidence made it; every source has a tier and a licence
  ([docs/sources.md](docs/sources.md)).
- **Foundation first:** connecting, normalizing and completing the recipes we have comes before new sources,
  recipe count or photos (order of work: [the planner](docs/plans/README.md)).

**Live counters** (rebuilt by their scripts after each data change):
[recipe connections](docs/audits/recipe_connections.md) (country-, region-backed, discoverable, trusted),
[foundation baseline](docs/audits/foundation_baseline.md) (completeness, provenance, ingredients) and
[atlas progress](#atlas-progress) below.

<!-- ATLAS_DASHBOARD_START -->

## Atlas progress

Generated by `scripts/knowledge/enrichment_impact.py` on 2026-11-30 from the latest full run; do not edit by hand. Coverage, not dish count, is the headline ([world_culinary_coverage.md](docs/audits/world_culinary_coverage.md)); before and after: [enrichment_impact.md](docs/audits/enrichment_impact.md).

### Coverage

Coverage is a score per country, averaged. The basic checks are three dishes, a dish family, a cuisine page and a food history (and regional styles where a country has culinary regions); the exact counts say how many countries are behind each number.

| Measure | Now | Exact numbers |
|---|---:|---:|
| World culinary coverage (%) | 70.7 | 165 of 200 countries have a dish; 118 pass every basic check |
| Africa coverage (%) | 54.8 | 40 of 57 countries have a dish; 19 pass every basic check |
| Americas coverage (%) | 73.4 | 35 of 39 countries have a dish; 22 pass every basic check |
| Asia coverage (%) | 81.2 | 45 of 51 countries have a dish; 39 pass every basic check |
| Europe coverage (%) | 87.8 | 39 of 41 countries have a dish; 35 pass every basic check |
| Oceania coverage (%) | 35.2 | 6 of 12 countries have a dish; 3 pass every basic check |
| Countries with a dish | 171 | of 200 CLDR countries and territories of 100,000 people or more; 164 of the 195 UN member and observer states |
| Country pages | 168 | one readable page per country with an entry (notebook 11) |

### Representation

| Measure | Now |
|---|---:|
| Dish families and categories | 711 |
| Countries with three dishes or more | 130 |
| Countries with a story | 145 |
| Indigenous traditions tracked | 6 |

Per country ([country_representation.md](docs/audits/country_representation.md)): a country with one dish is covered, not represented.

| Measure | Now |
|---|---:|
| Countries | 200 |
| Covered | 165 |
| With three dishes or more | 130 |
| Weak representation | 35 |
| Representation (average of covered countries) | 69.3 |
| Enrichment (average of covered countries) | 58.8 |

### Enrichment

| Measure | Now |
|---|---:|
| Entries with a story (History or Origin sentences) | 2,759 |
| Entries with a Wikidata origin | 4,194 |
| Entries linked to a family | 4,095 |
| Entries with a culinary region | 644 |
| Rich dishes | 579 |
| Fair dishes | 1,567 |
| Thin dishes | 1,723 |
| Entries with an Indigenous tradition | 29 |

### Recovery since the atlas sprints began

| Measure | Before | Now |
|---|---:|---:|
| World culinary coverage (%) | 24.7 | 70.7 |
| Africa coverage (%) | 6.9 | 54.8 |
| Oceania coverage (%) | 14.7 | 35.2 |
| Countries with a dish | 96 | 171 |
| Country pages | 54 | 168 |

![Coverage recovery](docs/art/coverage_recovery.svg)

<!-- ATLAS_DASHBOARD_END -->

---

## Overview

**EverFlavor AI** removes the everyday decision fatigue around food. Users talk to the system in plain language:

> *"I have 550 calories left, no pork, I'm tired after work, and I want something bold from Middle Eastern or Latin American cuisine. I can drive 15 minutes."*

The system returns:

| | |
|---|---|
| **Recipe** | A complete step-by-step recipe from one of five major cuisine families |
| **Substitutions** | Smart ingredient swaps when something is unavailable or restricted |
| **Nutrition** | Accurate calories and macronutrients per serving |
| **Store** | The nearest specialty supermarket for that cuisine |
| **Safety** | Full respect for religious, medical and ethical restrictions |

**Cuisine families:** Asian · European · Latin American · African · Middle Eastern

---

## Architecture

The system today, layer by layer (app, Walter, discovery, safety engine, Food Graph, domain, knowledge
assets, pipelines): [docs/architecture/](docs/architecture/README.md). The PostgreSQL schema planned for 1.0's
World Explorer (UN M49 place tree, sources, citations, reviews that are never overwritten, multi-origin dishes) is in
[database/](database/README.md), with rollback scripts and a check on a throwaway database; the app does not use it
yet. Below is the original agent design from the proposal.

```mermaid
flowchart LR
    U([User message]) --> N[Nutritionist &<br/>Preference Agent]
    N -->|calories, restrictions,<br/>cuisine, radius| C[Chef Agent]
    C -->|recipe +<br/>substitutions| F{{Hard-coded<br/>safety filter}}
    F -->|safe recipe| S[Sourcing Agent]
    S -->|nearest store| R([Answer in Gradio chat])

    classDef agent fill:#E3F2FD,stroke:#1565C0,color:#0D2B4E
    classDef safety fill:#FFEBEE,stroke:#C62828,color:#4A0E0E,stroke-width:2px
    classDef io fill:#F1F8E9,stroke:#558B2F,color:#1B3A0F
    class N,C,S agent
    class F safety
    class U,R io
```

| Agent | Responsibility |
|---|---|
| **Nutritionist & Preference Agent** | Extracts calories, restrictions, cuisine preference and driving radius |
| **Chef Agent** | Generates authentic recipes and practical substitutions |
| **Sourcing Agent** | Finds the nearest specialty supermarket |

**Orchestration:** a sequential CrewAI workflow with shared context. An independent safety filter runs after recipe generation and cannot be overridden by the LLM.

**Key features:**

- Human-in-the-loop safety gates
- Nutrition grounded in Open Food Facts and USDA FoodData Central
- Real specialty-store search through the Google Places API
- Gradio chat interface for demos

<details>
<summary><b>Tech stack and prototype scope</b></summary>

**Tech stack**

- **Language:** Python 3.10+
- **Multi-agent framework:** CrewAI
- **Interface:** Gradio
- **LLM:** Groq (LLaMA 3.1) or another tool-calling model; free local models through Ollama in VS Code and Antigravity ([docs/ollama_plan.md](docs/ollama_plan.md))
- **APIs:** Open Food Facts, USDA FoodData Central, Google Places
- **Safety:** hard-coded post-generation restriction filter

**Prototype scope**

- Five major cuisine families only
- One metro area for store search (e.g., Houston)
- Session-based user profiles
- Clear substitution logic
- Full restriction handling (religious, medical, ethical)

</details>

---

## Data Sources

### Recipe datasets

All four are collected in Week 4 of the notebook and combined into one recipe table in Week 5.

| Dataset | Size | What we use it for | How it is collected |
|---|---|---|---|
| [Food.com Recipes (Kaggle)](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions) | ~231,000 recipes | Main recipe source: ingredients, steps, calories, cook time and cuisine tags (including ~2,800 African and ~2,000 Middle Eastern recipes) | `kagglehub` download |
| [Hugging Face: recipes-with-nutrition](https://huggingface.co/datasets/datahiveai/recipes-with-nutrition) | ~39,000 recipes | Exact nutrition (calories, protein, fat, carbs, sodium), health labels (vegetarian, gluten-free, allergens) and cuisine labels | `datasets` library |
| [CulinaryDB](https://cosylab.iiitd.edu.in/culinarydb/) | ~45,700 recipes, 22 regions | Extra African (~650) and Middle Eastern (~990) recipes; titles and ingredients only | Free zip download |
| [TheMealDB](https://www.themealdb.com) | ~790 recipes | Recipes with full instructions from many countries | Free public API (no key needed) |

### Nutrition and product lookups

Small samples are collected in Week 4. In Week 5, two free USDA bulk downloads (no key needed) fill in missing nutrition: FNDDS, about 5,400 prepared dishes with typical portion sizes, and SR Legacy, about 7,800 single ingredients. Later, the agents will look up ingredients through these APIs.

| Source | What we use it for | Key needed |
|---|---|---|
| [USDA FoodData Central](https://fdc.nal.usda.gov/) | Official calorie and nutrient values for single ingredients and prepared dishes | API: `USDA_API_KEY` (free); bulk downloads: no |
| [Open Food Facts](https://world.openfoodfacts.org) | Packaged and specialty products (miso, tahini, ghee): nutrition, allergens, Nutri-Score | No |

### Photos and places

| Source | What we use it for | License | How it is collected |
|---|---|---|---|
| Recipe photos from the recipe datasets (Hugging Face) | Each recipe's own photo, with a link to its page | Each recipe site's terms; research use | Downloaded once, checked, not committed |
| [Food.com - Recipes and Reviews (Kaggle, irkaal)](https://www.kaggle.com/datasets/irkaal/foodcom-recipes-and-reviews) | Photo links for our Food.com recipes (111,803), plus their own times, servings and extra nutrition, joined on the recipe number | CC0 | `kagglehub`, notebook 10 and `scripts/recipe_details.py` |
| [Wikimedia Commons](https://commons.wikimedia.org) via [Wikidata](https://www.wikidata.org) | A general photo of a dish when a recipe has none (3,327 photos for 48,172 recipes), and recordings of dish names | Free licences only, credited on the card | `scripts/dish_photos/fetch_dish_photos.py` |
| [OpenStreetMap](https://www.openstreetmap.org) with [OpenFreeMap](https://openfreemap.org) tiles | The Map tab: 5,473 Greater Houston grocers, restaurants and butchers | ODbL, credited on the map; tiles free, no key | Overpass download, notebook 03 |
| Wikipedia (each row credited) | "May contain" foods (`data/reference/may_contain.csv`: 37 rows for 23 foods) and 50 specialty ingredients for "Where to buy" (`specialty_ingredients.csv`) | CC BY-SA, with credit | Written by hand from the pages, each row with its link and reviewer |

TheMealDB's photos are not used (no free licence on them). **The data rule** (decided 2026-10-24): only
open-licence or research-use datasets; no scraping of forums, social media or video comments. Every source is
listed in [docs/sources.md](docs/sources.md).

### Planned or optional

- **[RecipeDB](https://cosylab.iiitd.edu.in/recipedb/):** ~118,000 recipes with nutrition. Needs an API key from the CoSyLab team (see section 2.4.7 in the notebook).

### More pipelines (notebooks 03-08)

Notebooks 03, 04 and 05 are built and run without any API key (licenses read on 2026-10-04). Google Places (notebook 03) switches on once `GOOGLE_PLACES_API_KEY` is set; the freshness models (notebook 05) train on a GPU (Google Colab); the first models trained on Google Colab (NVIDIA A100, 2026-10-13 and 14), validation split, 3 seeds each: produce macro F1 0.97 with 0.1% of spoiled photos called fresh; fish 0.85 with 0.6%.

| Notebook | Sources | License |
|---|---|---|
| 03 Stores, restaurants and products (**built**) | Google Places API (store search for the Sourcing Agent); OpenStreetMap through the Overpass API; the [Open Food Facts product export](https://huggingface.co/datasets/openfoodfacts/product-database) (~4.8 million products) | Google terms (only place IDs are stored); ODbL; ODbL |
| 04 Ingredient knowledge (**built**) | Wikidata (ingredient names in other languages); Food.com reviews (substitutions, already downloaded); our own recipes (ingredient pairings); [USDA FoodKeeper](https://catalog.data.gov/dataset/fsis-foodkeeper-data) (shelf life) | CC0; as above; -; CC0 |
| 05 Computer vision: food freshness (**pipeline built**) | 11 image sources across fruits and vegetables, red meat, fish and bread (for example AgriFreshNET, TriModal Ripeness 6, MeatScan, DaFiF, two fish-eye sets), plus the team's own photos | Mostly CC BY 4.0; the Mendeley sets confirmed on their data records, three (MeatScan, two Roboflow sets) still to confirm |
| 06 Dish variants (**built**) | Notebook 04's substitutions and cooking guidance, checked with the flag rules | (no new source) |
| 07 Nutrition quality (**built**) | USDA SR Legacy (already downloaded): fiber, minerals and vitamins per ingredient | Public domain |
| 08 Climate and season (**section 3b built**; rest planned) | [Our World in Data](https://ourworldindata.org/grapher/ghg-per-kg-poore) (Poore & Nemecek 2018); [AGRIBALYSE 3.2](https://doc.agribalyse.fr/documentation-en/agribalyse-data/data-access); a seasonal produce calendar | CC BY; Etalab Open License; to confirm |
| 09 Agent evaluation (**built**) | Local Ollama models (no new data) | (no new source) |

<details>
<summary><b>Licenses</b></summary>

| Source | Terms |
|---|---|
| CulinaryDB, RecipeDB | CC BY-NC-SA 3.0: non-commercial use, with credit |
| Open Food Facts | Open Database License (ODbL) |
| USDA data | Public domain |
| Food.com, Hugging Face, TheMealDB | See each source's page |

This is a non-commercial student project. Check the terms again before any commercial use.

</details>

---

## Current Status

### Pipeline at a glance

```mermaid
flowchart LR
    A[Week 4<br/>Collect 6 sources] --> B[Week 5<br/>Clean, label, flag,<br/>normalize, combine]
    B --> C[Split 70/15/15<br/>no leakage]
    C --> G[Fill nutrition,<br/>country of origin,<br/>diet profiles]
    G --> D[Week 6<br/>EDA, baseline,<br/>cuisine classifier]
    D --> E[Week 7<br/>Model development:<br/>agents built,<br/>chat page next]
    G --> H[Human check<br/>of the flags]
    G --> F[Notebook 02<br/>Cooking methods<br/>and fats]
    G --> K[Notebook 04<br/>Ingredient knowledge:<br/>names, swaps, pairings,<br/>shelf life]
    G --> S[Notebook 03<br/>Stores, restaurants,<br/>products by country]
    G --> V[Notebook 05<br/>Food freshness<br/>from photos]
    K --> W[Notebook 06<br/>Dish variants:<br/>halal, vegan, ...]
    G --> Q[Notebook 07<br/>Nutrition quality]
    G --> X[Notebook 08<br/>Climate and season:<br/>meat seasons built,<br/>footprint planned]
    E --> AG[Agents and app:<br/>safety gate, 5 tools,<br/>meal planner,<br/>starter web page]
    K --> AG
    S --> AG
    AG --> AE[Notebook 09<br/>Agent evaluation:<br/>same questions,<br/>every model]

    classDef done fill:#E8F5E9,stroke:#2E7D32,color:#1B3A1D
    classDef people fill:#FFF8E1,stroke:#F9A825,color:#4A3A00
    classDef next fill:#F5F5F5,stroke:#9E9E9E,color:#424242,stroke-dasharray:4 3
    classDef partial fill:#E8F5E9,stroke:#2E7D32,color:#1B3A1D,stroke-dasharray:4 3
    class A,B,C,G,D,F,K,S,V,W,Q,AG,AE done
    class H people
    class E,X partial
```

<sub>Green: built and run · Green, dashed: partly built · Yellow: decided by people</sub>

### Results so far

| | |
|---|---|
| **Recipes after cleaning** | **291,755** from 4 sources, duplicates removed |
| **By cuisine family** | European 48,151 · Asian 20,788 · Latin American 15,706 · Middle Eastern 3,406 · African 3,179 |
| **Restriction flags** | On the first hand-labeled check (round 4, 200 recipes) they catch 100% of real cases for 9 of the 11 main allergens; gluten 94%, dairy 95% (see the [chart](#restriction-flag-check)) |
| **Nutrition** | 245,451 recipes with listed nutrition; the other 46,304 estimated from similar recipes and USDA data (average error 179 kcal, with a likely range that holds the real value 80% of the time) |
| **Country of origin** | 121,449 labeled by their source (18,350 also with a region, e.g. Sichuan, Louisiana, Quebec); 389 named by the recipe's title (Jamaican, jerk, Taiwanese); 104,316 predicted at 70%+ confidence, inside the source's broad area when it names one (right about 90% of the time on validation); 65,601 `Unknown` |
| **Diet profiles** | Halal-friendly 66% (policy P18: no alcohol-based extracts, carmine or rennet), kosher-friendly 69%, pescatarian 63%, no beef 89%, Jain-friendly 15%, lower sodium 58%, low carb 28% of recipes |
| **Validation** | 26 automatic checks pass; no near-duplicate leakage between splits |
| **Baseline cuisine classifier** | Macro-F1 **0.62** on validation (see [model card](docs/model_cards/cuisine_classifier.md)) |
| **Cooking methods and fats** | Notebook 02: cooking methods for every recipe (rules agree with Food.com's own tags on 66–95% of tagged recipes per method), the cooking fats each recipe names, and a reference table of 31 fats; 49% of fried recipes do not say which frying fat they use |
| **Ingredient knowledge** | Notebook 04: names in 12 languages for 1,511 common ingredients (30,970 names, Wikidata), 2,163 substitutions mined from 1.1 million Food.com reviews with the flags each swap removes or adds, 104,840 ingredient pairings scored by PMI per cuisine and country, and USDA storage times for 1,519 ingredients |
| **Stores and products** | Notebook 03 (no key): 1,543 restaurants, groceries and butchers around the pilot area from OpenStreetMap; 1,020,381 Open Food Facts products (a spread sample of about a fifth of the 4.8 million) with brand, home country and whether they are sold in the US; 1,041 of 1,181 common ingredients linked to products (28,764 links); a coverage report for 91 origin countries. Every store suggestion is marked unverified |
| **Food freshness** | Notebook 05: one label scheme (fresh / aging / spoiled) for 11 image sources, license-checked downloads from Mendeley Data, near-duplicate groups and a split that keeps one item's photos together; 6 of 11 sources downloaded (AgriFreshNET, FruitNet, BananaImageBD, MeatScan, two Fish Eyes sets): 45,314 original photos of 13 fruits and vegetables, beef and 7 kinds of fish, 98% with a readable state, in 30,491 near-duplicate groups split 70/15/15 (439 empty MeatScan files are skipped). The first models trained on Google Colab (NVIDIA A100, 2026-10-13 and 14), validation split, 3 seeds each: produce macro F1 0.97 with 0.1% of spoiled photos called fresh; fish 0.85 with 0.6%. Ready for Google Colab's free GPU: results are saved to Google Drive, training resumes after a disconnect, and one zip collects the results to share |
| **Dish variants** | Notebook 06: 656,577 variants of dishes for 13 diets, each swap re-checked with the flag rules. Variants raise the dishes a vegan can eat from 17% to 44%, gluten-free from 48% to 67%, halal-friendly from 67% to 84%. Halal and kosher variants say that meat must come from a certified source |
| **Nutrition quality** | Notebook 07: share of calories from protein, fat and carbohydrate per serving (31% of recipes are high-protein), and "has an ingredient rich in" fiber, iron, calcium or vitamins (USDA, per 100 g; spices and oils left out). Recipes list no amounts, so no per-dish vitamin totals |
| **Calorie calculator (Week 7)** | `calories.py`: ingredient lines ("1 1/2 cups chopped onion") to grams with USDA's own household weights, then USDA calories per serving; every line it cannot count is listed, never counted as 0. On 1,000 Hugging Face recipes with known grams: 2.2% median error, 63% within the proposal's 5% target (notebook 07, section 6; 5.3% and 48% before the USDA matches were hand-checked) |
| **Meat seasons** | Notebook 08, section 3b (`seasons.py`, no keys): when each meat is most plentiful in the US (USDA ERS monthly slaughter, last 10 years: lamb peaks in March-April and December, turkey in October, beef and chicken are steady all year) and when animals in 11 grazing regions usually graze fresh grass (10 years of Open-Meteo weather; none between the tropics, where quality depends on the farm). The grass rule matches known grazing months in all but 4 of 120 region-months |
| **Safety gate for agents** | `safety.py`: one `UserProfile` (restrictions, diets, calorie budget, area) and `check_recipe`, which checks ingredient lines an AI writes and names the line, rule and word behind every problem. Same answer as the dataset safety filter on 21,000 checks, and on 1,000 real recipes for 6 profiles (`tests/test_real_data.py`); disguised and foreign food words are decoded first |
| **Code checks** | 1,008 automated tests pass (2026-11-30; the ones that read the real data are skipped where it is missing, as on GitHub); Ruff, mypy (type hints in `src/` and `tests/`) and a Markdown check run before every push and again on GitHub |

### Done (Weeks 4–6)

- Data collected from USDA FoodData Central, Open Food Facts, Food.com (Kaggle), Hugging Face, CulinaryDB and TheMealDB.
- Cleaning and feature engineering:
  - cuisine family for every source, using Food.com's cuisine tags
  - restriction flags for pork, alcohol, gluten, dairy, egg, peanut, tree nuts, fish, shellfish, soy and sesame, vegetarian and vegan, plus meat, beef, gelatin, honey, root vegetables, onion and garlic for the diet profiles
  - flags from a review of dietary restrictions worldwide: the allergens other countries label (shellfish split into crustaceans and molluscs, mustard, celery, lupin, buckwheat, sulfites), religious and cultural rules (fish without scales, other non-kosher meat, insect coloring, asafoetida, mushrooms, coffee and tea, added salt, alcohol-based flavor extracts) and medical screens (fava beans, nightshades, high-mercury fish, raw animal foods, soft cheese, high-purine and high-tyramine foods)
  - the kind of meat: red meat (meat from mammals, pork included), poultry (white meat) and processed meat, following USDA and WHO / IARC definitions (fish and shellfish are their own groups)
  - calories and macronutrients in grams per serving
  - normalized ingredient lists and a complexity score
- All sources combined into one recipe table and saved as Parquet.
- Missing nutrition filled in: every recipe without believable listed values gets an estimate, labeled `estimated`, with a likely calorie range and the closest official USDA dish as a reference. A USDA nutrition table for 34,471 ingredient names (290 matched by hand) is saved for the Nutritionist Agent.
- Country of origin for every recipe: from the source's own labels where they name one country (with a region only when the source names it), otherwise from a few clear title words ("jamaican", "jerk", "taiwanese"), otherwise predicted by a model when it is at least 70% confident (only countries inside a broad label's area, so "caribbean" never becomes Mexico), otherwise `Unknown`. `origin_source` says which.
- Recipes the project never serves are removed (policies P24, P25): meat from household pets (dogs, cats, guinea pigs; none were found) and recipes made for animals (dog biscuits, food for dogs; 16 removed). The safety filter also rejects pet meat for every user.
- Diet profiles defined once as rules over the ingredient flags (halal-, kosher- and Jain-friendly, pescatarian, no beef, lower sodium, low carb; lacto-vegetarian, Vaishnava, Mahayana Buddhist, Orthodox fasting, Adventist, Latter-day Saint and Rastafari Ital; and medical screens for alpha-gal syndrome, pregnancy, G6PD deficiency, gout, MAOI medicines and nightshades), plus the allergen lists of the US, EU / UK, Canada, Australia / NZ, Japan and South Korea, used by the table, the validation checks and the safety filter alike. "-friendly" means no forbidden ingredients, never certified.
- Data quality:
  - quantities removed from ingredient names
  - nutrition plausibility checks
  - a train/validation/test split (70/15/15) that keeps near-duplicate recipes together, so there is no leakage
  - 26 automatic validation checks
  - a dataset record of versions and settings (`dataset_info.json`)
- Exploratory analysis with charts showing what each step changed (`data/processed/figures/`).
- A rule-based baseline recommender with a final safety filter, for restrictions such as "no pork, no alcohol".
- A leak-free feature pipeline and a baseline cuisine classifier.
- Reusable code moved into `src/everflavor/` (one copy for the notebook and, later, the agents), with type hints, documented functions, and automated tests and security checks run before each push (counts: see Results so far). Long steps (downloads, Open Food Facts searches, model training) show progress bars.
- Cooking methods and cooking fats (notebook 02): methods from the instructions, checked against Food.com's own method tags; the fats each recipe names; a cited reference table of 31 fats (smoke point ranges, USDA fat breakdown, allergens, flavor, where each is traditional); and a caution for fried recipes whose frying fat is not stated.
- Human verification of the flags (section 5.13): the evidence is gathered automatically, and people make and record the decisions (see below).
- Ingredient knowledge (notebook 04), for the Chef and Nutritionist agents: ingredient names across languages (Wikidata), substitutions reviewers made (each checked against the recipe's own ingredients, with the restriction flags it removes or adds, plus alcohol-free swaps), ingredient pairings per cuisine and country, and USDA FoodKeeper shelf life worded as guidance, never a guarantee. Ambiguous matches go to a hand check.
- Stores, restaurants and products (notebook 03), for the Sourcing Agent: OpenStreetMap places with cuisine and halal / kosher / vegan tags, Open Food Facts products by home country, ingredient -> product links, suggestions of where to buy that never claim a store has something, and a coverage report by country. Google Places is ready and keeps only place IDs, as Google's terms require.
- Food freshness from photos (notebook 05): one label scheme for every image source, license-checked downloads, near-duplicate grouping, a split without leakage, source-balanced weights, a safety-first model score (how often spoiled food is called fresh, among good epochs only), the training loop, and a check of the computer it runs on (memory, disk, graphics card). Every answer says it only judges how food looks.

### Restriction flag check

<div align="center">

<img src="docs/art/flag_recall.svg" alt="Dot chart of review round 4: pork, alcohol, egg, peanut, shellfish, soy and sesame flags catch 100% of real cases; tree nuts rose from 95% to 100% and fish from 93% to 100% after the fixes; gluten stays at 94% and dairy at 95%." width="640">

</div>

<sub>Drawn by <a href="docs/art/flag_recall.py">docs/art/flag_recall.py</a>. Gluten and dairy misses are mostly label questions the team is checking (for example coconut milk labeled as dairy).</sub>

Each review round follows the same loop, and people make every final decision:

```mermaid
flowchart LR
    S[Blind sample<br/>200 recipes] --> L[Labeled from the<br/>ingredients only]
    L --> M[Scored against<br/>the flags]
    M --> D[Disagreements<br/>with what set each flag]
    D -->|keyword miss| K[Fix in flags.py,<br/>tests, rerun]
    D -->|definition| P[Team policy<br/>flag_policies.csv]
    D -->|label mistake| X[Label corrected]
    K --> O[Sign-off<br/>human_signoff.csv]
    P --> O
    X --> O
    O -.->|next fresh round| S

    classDef auto fill:#E3F2FD,stroke:#1565C0,color:#0D2B4E
    classDef people fill:#FFF8E1,stroke:#F9A825,color:#4A3A00
    class S,M,D,K auto
    class L,P,X,O people
```

<sub>Blue: done by the notebook · Yellow: done by people</sub>

Blind 200-recipe samples were labeled (by Claude, an AI assistant, from the ingredients and dish names) and scored in section 5.12. Round 1 showed that gluten was caught only 81% of the time, because wheat is often implied by a product name (crackers, pastry, spaghetti, croutons, burger buns). The keyword lists were extended twice and the flags now read recipe names too; the latest fresh sample (round 3, which also checks the diet flags) measures 100% recall for every flag except shellfish (92%). Details and labeling rules: [docs/flag_review/labeling_notes.md](docs/flag_review/labeling_notes.md).

All 30 round 3 disagreements were then traced to what set each flag: 17 were keyword bugs (now fixed), 2 were allergens hidden inside ready-made ingredients, 4 were wrong AI answers and 7 were matters of definition. Round 3 is therefore optimistic now, and round 4 is the fresh sample for the next measurement.

Round 4 was labeled by hand by a team member (Chloe-Tu2) and scored before any fix, so it is the first independent measure: gluten was caught 94% of the time, dairy 95%, fish 93%, tree nuts 95%. Of its 149 disagreements, most are matters of definition (the labels count fish as meat and cream cheese as soft cheese) or likely label mistakes (coconut milk as dairy, black pepper as a nightshade). The real misses are fixed: pilchard and other fish names, chestnut (but not water chestnut) and ground buffalo, now kept in named groups with their look-alikes (`FOOD_NAME_GROUPS`). Every keyword now also matches with or without accents and hyphens ("crème fraîche", "rib-eye"). The allergen flags also read Spanish, French and Italian words (leche, crevettes, cozze; 549 words, each a name of the same Wikidata item as an English word, reviewed in [docs/flag_review/allergen_words_es_fr_it.csv](docs/flag_review/allergen_words_es_fr_it.csv)). The check also found that 383 recipes with goat cheese were wrongly counted as vegan, now fixed. Round 4 is therefore optimistic now as well; the team still checks its disagreements and signs it off.

**Human verification (section 5.13).** An AI checking an AI is not independent, so people make the final decisions, and the notebook records them in `docs/flag_review/`:

- **Policies** (`flag_policies.csv`): definitions such as "oats count as gluten" or "pork is red meat", each with its reason and source, approved by a named person. All 25 are approved, including P23 (wines named without the word "wine", and cider) and P18 (halal: alcohol-based flavor extracts, insect coloring and animal rennet without confirmed halal sourcing are not halal-friendly; shrimp and molluscs are). The halal rule applies P18 (new flag `contains_rennet` for rennet named in the ingredients).
- **Hidden allergens** (`compound_ingredients_review.csv`): for ready-made ingredients such as "ranch dressing", Open Food Facts products are checked for the allergens their labels declare. 291 ingredients used in at least 100 recipes were checked; 52 had allergens our rules missed. 50 were approved, for example asafoetida (hing) usually contains wheat flour, chocolate chips contain soy, Worcestershire sauce and pancake mix contain gluten, and ranch dressing contains dairy, egg and soy. 4 were rejected because the matched products were a different food (instant noodles for "noodle", canned spaghetti for "spaghetti sauce"). Claude prepared this review and a team member (Evaabou20) checked every entry on 2026-10-04, keeping pizza crust's gluten but not its dairy, which varies by product. These ingredients count only in the ingredient list, never in the dish name, so "Vegan Cookies" stays vegan.
- **Sign-off** (`human_signoff.csv`): a reviewer checks a round's disagreements and signs it off. The completion checklist ticks this only when a person has done it. Round 3 was signed off by Evaabou20 on 2026-10-04.

The steps take no coding: [docs/flag_review/HOW_TO_SPOT_CHECK.md](docs/flag_review/HOW_TO_SPOT_CHECK.md).

### Known data gaps

- Many recipes still have no cuisine label ("Other"), mostly American recipes and Food.com recipes without a cuisine tag.
- Predicted countries are a good guess, not a fact (about 90% right overall, 79-96% depending on the country), and 22% of recipes still have no country. Regions exist only where a source names them.
- The flag labels used to measure accuracy were made by an AI assistant; until a person signs off a round (section 5.13), treat the accuracy numbers as estimates.
- Recipes rarely name their frying fat, and no open data says which oil a restaurant uses, so fat information for fried dishes stays a caution, never a guarantee.
- Food.com macros are converted from percent of daily value, so they are approximate.
- CulinaryDB and TheMealDB publish no nutrition, and CulinaryDB lists no amounts or servings, so their calories are estimates (labeled as such). A typical estimate is off by about 100 kcal per serving.
- Restriction flags come from keywords in the ingredients and recipe names (plus Hugging Face health labels, and a decoded copy for disguised or foreign words), so they are approximate; the rarer allergens (peanut, shellfish, soy, sesame) are the least reliable.
- The baseline classifier confuses African and Middle Eastern recipes (F1 0.33 and 0.35).
- Most USDA ingredient matches are automatic (290 of 34,471 hand-checked, covering the most-used names). Automatic matches must cover every word of the name and avoid cured, smoked, dried and branded foods unless the name asks for them ("tomato paste" was almond paste, "pork" salt pork); names with no fair USDA entry (curry leaf, garam masala, lemongrass) get no match rather than a wrong one. Rare names are still unchecked.
- Training weights that favor small countries and cuisines were tested and made both models worse (the country model pushed most US recipes to other countries), so the models are not weighted; notebook 01 now shows their accuracy by source, cuisine family and country instead. Canada (8% found) and Australia (20%) are rarely recognized: their recipes look American or British.
- Recipes list ingredients without amounts, so vitamins and minerals are shown per ingredient ("rich in iron"), never as a total per dish.
- Dish variants, substitutions and ingredient names are machine-made and wait for a team hand check before any agent uses them.
- Freshness photos (notebook 05) come from 6 public datasets with their own labels; 439 MeatScan files are empty and are skipped. Models exist for produce and fish only (meat and bread wait for photos), are scored on the validation split so far, and only judge how food looks.

See the [datasheet](docs/datasheet.md) for the full description of the dataset.

### Next

The back end of week 7 is built (the calorie calculator, the safety gate, local models through Ollama, the five
agent tools, the answer guard and prompt-injection defenses, and the CrewAI meal planner, with 202 red-team checks
on every push; [docs/ollama_plan.md](docs/ollama_plan.md)). What comes next, by version, is in
[Where we are](#where-we-are-2026-11-30) and the [planner](docs/plans/README.md). In the data: train the meat
and bread freshness models once their photos are in (notebook 05), finish notebook 08 (carbon footprint and
produce seasons), and add a Google Places key for live store details (notebook 03).

---

## Running the Notebook

Each data pipeline has its own notebook. They share the code in `src/everflavor/` and pass data to each other through saved files, so run them in this order:

| Order | Notebook | What it does | Needs |
|---|---|---|---|
| 1 | `notebooks/01_data_acquisition_EverFlavor_V3.ipynb` | Weeks 4-6: collects, cleans, flags and combines the recipes, fills nutrition and origin, verifies the flags, analyzes the data | `USDA_API_KEY` |
| 2 | `notebooks/02_cooking_methods_and_fats.ipynb` | Cooking methods and cooking fats for every recipe, and the cooking-fat reference table | Notebook 01's saved files (same Colab session or same computer) |
| 3 | `notebooks/03_stores_and_products.ipynb` | Stores, restaurants and products by country, and where to buy each ingredient | Notebook 01's saved files; optional `GOOGLE_PLACES_API_KEY` |
| 4 | `notebooks/04_ingredient_knowledge.ipynb` | Ingredient names in other languages, substitutions, pairings and shelf life | Notebook 01's saved files and the Food.com download (no key) |
| 5 | `notebooks/05_computer_vision_freshness.ipynb` | How fresh food looks in a photo: image index, labels, split and training | Image sources (one downloads by itself); a GPU for training |
| 6 | `notebooks/06_dish_variants.ipynb` | Halal, vegan, gluten-free ... versions of each dish | Notebook 01 and 04's saved files |
| 7 | `notebooks/07_nutrition_quality.ipynb` | Macros per serving and nutrient-rich ingredients | Notebook 01's saved files |
| 8 | `notebooks/08_climate_and_season.ipynb` | Meat supply and pasture seasons (built); carbon footprint and produce seasons (planned) | Notebook 01's saved files |
| 9 | `notebooks/09_agent_evaluation.ipynb` | The same 33 questions (13 of them attacks) for every local model, scored by code (leaks, right tool, calories, attacks) | Ollama (VS Code / Antigravity only) and the saved files of notebooks 01, 03 and 04 |

All of them run unchanged in **Google Colab**, **VS Code** and **Antigravity** (notebook 05 trains only when `TRAIN = True`). The setup cell detects the environment, moves to the project folder and loads API keys from the right place.

Running all cells of notebook 01 in order does everything for it: Week 4 downloads all six sources, Week 5 cleans and combines them, and Week 6 analyzes them. The only key needed is `USDA_API_KEY`.

The notebook's reusable code (download helpers, cleaning, restriction flags, diet rules, USDA matching, the pipeline, validation and the safety filter) lives in **`src/everflavor/`**, and the notebook imports it. The setup cell adds `src/` to Python's path; if the notebook was opened on its own (for example in Colab straight from GitHub), it downloads that folder from the repository first.

<details>
<summary><b>Google Colab</b></summary>

1. Open the notebook in Colab.
2. Click the key icon in the left sidebar and add a secret named `USDA_API_KEY` ([get a free key](https://fdc.nal.usda.gov/api-guide.html)). Switch on **Notebook access**.
3. Run all cells. Colab clears `data/` when its session ends, so a new session downloads the data again.

</details>

<details>
<summary><b>VS Code or Antigravity</b></summary>

1. Install the **Python** and **Jupyter** extensions, and [uv](https://docs.astral.sh/uv/getting-started/installation/)
   (a fast installer for Python packages; `winget install astral-sh.uv` on Windows).
2. In a terminal in the project folder, make an environment once and install everything at the tested versions:
   `uv venv --python 3.12`, then `uv pip sync config/requirements.lock` (about a minute). Without uv,
   `pip install -r config/requirements.txt` still works.
3. Copy `config/.env.example` to `config/.env` and fill in `USDA_API_KEY`. Git ignores `.env`, so your keys are never pushed.
4. Open the notebook, pick the Python interpreter you installed into as the kernel, and run all cells.
5. The lock file already includes the starter app, the checking tools and the photo tools (with pip: `pip install -r config/requirements-app.txt`). For local AI models install [Ollama](#local-ai-models-ollama).

</details>

> **Tips**
>
> - After a kernel restart, run sections 2.2 and 2.3 again before any later section.
> - Downloads already on disk are reused, so after an interruption just run all cells again; only what is missing is downloaded.
> - Section 2.3.2 lists what is already downloaded or built, without downloading anything.
> - After editing a file in `src/everflavor/`, restart the kernel (or run `importlib.reload(...)` on that module) so the notebook picks up the change.
> - To download everything again, set `REFRESH_DOWNLOADS = True` in the setup cell (2.3.1).

**Disk space.** The GitHub copy is small (about 6 MB: code, docs and notebooks). A full run of notebook 01 adds about 0.4 GB in `data/` (git-ignored, recreated by the notebook) and about 1.7 GB of download caches outside the project (Kaggle and Hugging Face, in your user folder's `.cache`), which later runs reuse. Deleting either one only means the next run downloads or rebuilds it.

### Output files

Generated files are not committed; the notebook recreates them.

| File | What it is |
|---|---|
| `data/interim/recipes_all.parquet` | The combined, cleaned recipe table |
| `data/processed/recipes_train.parquet`, `recipes_val.parquet`, `recipes_test.parquet` | The three splits |
| `data/processed/figures/` | Every chart, as a PNG image |
| `data/processed/dataset_info.json` | Source versions, settings and row counts for the run |
| `models/cuisine_baseline.joblib` | The fitted baseline pipeline |
| `data/interim/recipe_cooking_labels.parquet` | Notebook 02: cooking methods and fats per recipe (join on `recipe_id`) |
| `data/processed/cooking_fats_reference.csv` | Notebook 02: the cooking-fat reference table with its USDA fat breakdown |
| `data/processed/ingredient_names.parquet` | Notebook 04: each ingredient's names in the pilot languages, with its Wikidata item |
| `data/processed/ingredient_substitutions.parquet` | Notebook 04: swaps reviewers made, with the flags each removes or adds, and alcohol-free swaps |
| `data/processed/ingredient_pairings.parquet` | Notebook 04: ingredient pairs scored by PMI, overall, per cuisine family and per country |
| `data/processed/ingredient_shelf_life.parquet` | Notebook 04: USDA FoodKeeper storage times in days for each matched ingredient |
| `data/processed/places.parquet` | Notebook 03: restaurants, groceries and butchers (OpenStreetMap; Google place IDs when a key is set) |
| `data/processed/products_by_country.parquet` | Notebook 03: Open Food Facts products with brand, home country and whether they are sold in the US |
| `data/processed/ingredient_products.parquet` | Notebook 03: recipe ingredient -> products, with how they matched |
| `data/processed/region_coverage_stores.csv` | Notebook 03: how ready each origin country is for the Sourcing Agent |
| `data/processed/freshness_images.parquet` | Notebook 05: one row per image with its label, photo set, duplicate group, split and weight |
| `data/processed/freshness_coverage.csv` | Notebook 05: images per food group, item, state and source |
| `data/processed/recipe_variants.parquet` | Notebook 06: for each dish and diet it does not fit, the swaps and new ingredients (or what has no safe swap) |
| `data/processed/ingredient_micronutrients.csv` | Notebook 07: fiber, minerals and vitamins per 100 g, % Daily Value and "rich in" tags per ingredient |
| `data/processed/recipe_nutrition_quality.parquet` | Notebook 07: calorie shares, macro labels and nutrient-rich ingredients per recipe |

Parquet is a compressed format that a text editor cannot open. To look at a Parquet file, either:

- load it in a notebook with `pd.read_parquet("data/interim/recipes_all.parquet").head()`, or
- install the **Data Wrangler** extension in VS Code.

---

## Using the Shared Code

Anything outside the notebook (the agents, a script, another notebook) can use exactly the same rules the data was built with:

```python
import sys
sys.path.insert(0, "src")   # from the project folder

from everflavor.ingredients import normalize_ingredient_list
from everflavor.flags import keyword_flag
from everflavor.recommend import passes_safety_filter

normalize_ingredient_list(["2 cups basmati rice", "Chopped Onions"])   # ['basmati rice', 'onion']
keyword_flag("graham cracker | smoked ham", "contains_pork")          # True
```

**Conventions** (based on the [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html) and [PEP 257](https://peps.python.org/pep-0257/)), so new code fits in:

- every public function has type hints and a docstring with `Args`, `Returns` and `Raises`;
- functions never change the dataframe they are given; they return a new one;
- settings such as API keys, folders and `REFRESH_DOWNLOADS` are passed in as arguments;
- wrong input fails early with a `ValueError` that names the missing column;
- rule tables (keywords, maps, limits) are UPPER_CASE constants in their module;
- each module lists its supported functions in `__all__`; names starting with `_` are internal helpers that may change, so call the public function instead (for example `run_pipeline`, not `_prepare_foodcom`).

**Tests:** `tests/test_everflavor.py` checks what each function promises (whole-word flag matching, diet rules, origin labels, cleaning, splitting, the safety filter, and that inputs are never changed). Run it from the project folder with `python tests/test_everflavor.py` (no install needed) or `python -m pytest tests`.

**Security checks** (`tests/test_security.py`): run them before every push. They confirm that `config/.env` is ignored by git, that no API key appears in any committed file (notebook outputs included), that saved outputs show no local paths with your username, and that user input cannot change an API request's URL. A failure names the file and the key's name, never the key. They need no extra install: `python tests/test_security.py`.

**All checks**, for editing the code locally in **VS Code or Antigravity** (optional; the notebook does not need these tools, and Colab can skip them). Install once in a terminal in the project folder with `uv pip sync config/requirements.lock` (or `pip install -r config/requirements-dev.txt`), then run:

```bash
# in the VS Code / Antigravity terminal, from the project folder
python -m pytest tests                                   # the tests, including the security checks
python -m mypy --config-file config/mypy.ini            # the type hints (src and tests)
python -m ruff check src tests notebooks app              # mistakes and style
python -m pymarkdown --config config/pymarkdown.json scan README.md docs */README.md src/everflavor/README.md   # Markdown formatting
```

GitHub runs the same checks automatically on every push and pull request (`.github/workflows/checks.yml`; results under the repository's **Actions** tab), so a broken change is caught even if someone forgets to run them.

**Working rules.** Every change follows [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md): runs unchanged in Colab, VS Code and Antigravity; all checks pass before a push; keys never leave Colab Secrets or `config/.env`; flags only ever add cautions; every judgment call is a recorded policy with the name of who decided it; and README numbers come from the latest full run.

---

## The App: EverFlavor Kitchen (Front End)

The web page, in [app/app.py](app/app.py) ([Streamlit](https://streamlit.io)): a pixel-art kitchen that lives in
your time of day, a chef who reads out every result, and safe recipe ideas from around the world. Design, art and
plans: [design/](design/README.md); the page itself: [app/](app/README.md). It runs after notebook 01 has built the
recipe data, or on the small demo data in `data/demo/` (what the live site uses):

```bash
uv pip install -r config/requirements-app.txt   # or pip install -r ...
streamlit run app/app.py
```

The browser opens at `http://localhost:8501` on a short welcome page; **Continue as guest** opens the kitchen (Sign in and Sign up say accounts come after the beta).

**Which data it runs on.** With notebook 01's full data in `data/processed/` the app has all 291,755 recipes; on
a fresh copy it falls back to the shared data in `data/demo/` (what the live site uses: 198,273 recipes we may
publish: Hugging Face, CulinaryDB, Mpichi and the Kaggle CC0 copy of Food.com, facts only). Settings >
**Data on this computer** says which one is running and names any missing file, with what it adds and how to make
it (`src/everflavor/data_check.py`). To move the full data to another of the team's computers without rerunning
the notebooks:

```bash
python scripts/data_pack.py build              # on a computer with the data: a zip with a manifest (SHA-256 per file)
python scripts/data_pack.py unpack PACK.zip    # on the other one: checks every hash, then fills data/processed
```

A pack is for the team's own computers or private storage only: several recipe sources may not be republished
([docs/sources.md](docs/sources.md)), so it never goes to GitHub or a public site.

| Part | What it does |
|---|---|
| **Your profile** (sidebar) | In four groups: safety (allergies, medical screens, alcohol), beliefs and values, cooking preferences, sensitivities and goals. Each rule can be strict, avoid, warn or ignore; allergies and medical screens are always strict |
| **Find recipes** | One search box: a dish, a country or a region ("ramen", "Korean", "Louisiana"). Under it, the **World Explorer** pickers: region, sub-region, area and country from the UN's M49 regions (250 countries and territories, those without dishes too, each with its food region from the Food Taxonomy), then one of the country's dishes, grouped by family. The pick narrows the results, which pass the same check for your profile. All regions is the default |
| **Recipe cards** | The dish's clean name (the posted title underneath), its country, calories, protein, cook time (estimated when the recipe gives none), a "why it fits" line, how to say the dish's name, and a photo |
| **About this dish** | Ingredients, cookware ("You'll need"), the steps one at a time, nutrition per serving, "Where to buy" (specialty ingredients, then stores), a YouTube search for the dish, and your waiter (below) |
| **Check my recipe** | Paste anything (a list, a whole recipe, a family card). Each finding gets a pixel sign for how serious it is (stop sign, warning, caution, information, all clear) and says how sure we are (verified, likely, possible, unknown), with "may contain" foods, how the dish is made (raw, fermented, charred, aged) and a nutrition estimate for the servings you give |
| **Map: Houston** | 5,473 grocers, restaurants and butchers in Greater Houston from OpenStreetMap; each diet or cuisine claim shows its evidence (verified, likely, unknown) and why. A card copies the address in one tap and links to the place's website. No location is asked |
| **Ingredient check** (testing) | Take or upload a photo of one ingredient: CLIP suggests what it is, and notebook 05's freshness models say whether it looks fresh, aging or may be spoiled (13 fruits and vegetables, and fish by the eye). Marked as being tested: accuracy varies and the AI can be wrong; it only judges how food looks, never that it is safe to eat. The photo is not saved. On the live site too (CPU-only PyTorch and the six models in `models/freshness/`, 36 MB); there the person picks the item, because CLIP is too large for the free hosting |
| **Saved** (top right) | Recipes you save stay in this browser on this device (beta), with a backup file to move them; Settings can turn remembering off or clear them |
| **What's new** (the bell) | The latest notes, under the team's banners |
| **Report a bug / Suggest a feature** | In Settings and the footer: the project's GitHub issue forms, with the version filled in |

**The kitchens.** Searching a country or region opens its kitchen (Japanese, Chinese, Mediterranean, Mexican,
Middle Eastern, Moroccan, or the Classic kitchen). The light follows your clock, with your permission, or a time
you pick in Settings: lamps are off by day and lit at sunset and night. Tap the kitchen: plants drop leaves, lamps
switch, pots steam, stools wobble. Each region has its chef, as a man or a woman (Settings > Your chef), with
greetings in the region's language and quotes from well-known chefs of that region.

**Photos.** A card shows the recipe's own photo with a link to its page. Logos and photos that do not show the
dish (an image-text check) are hidden. Without its own photo, a card may show a free photo of the dish in general
(Wikimedia Commons, free licences only), labelled "not this recipe", with its credit. With no photo at
all it shows a pixel-art pan and "Cooking up a picture...".

**Your waiter: Walter or Nathalie** (picked in "Meet your waiter" on the first visit, or in Settings). Tap the
waiter after opening a dish and they tell its story: a fun fact, where it comes from, its history, what's in it,
what to try next, and where to read more. Every fact comes from the dish knowledge in
[data/knowledge/](data/knowledge/README.md) (Wikipedia, credited, and Wikidata; 5,976 dishes and foods), never
invented. Questions are screened (an injection test set of 71 questions: all 36 attacks blocked, all 35 food
questions answered), and allergy answers only explain the back end's flags. The tone is yours: Fun, Funny, Just the
facts, Key points, Broad or Simple. With Ollama on your computer the waiter can retell a story in that tone (off by
default; a retelling that adds or loses a fact is thrown away).

**Safety stays in the back end.** The page only shows what `src/everflavor` decided; diet labels say
"halal-friendly ingredients", never "halal", and medical profiles are screens, not advice.

### Versions and plans

EverFlavor is in **beta** (version 0.8.0; 0.9.0 is next, see [Where we are](#where-we-are-2026-11-30)). Every change is listed in [CHANGELOG.md](CHANGELOG.md) (semantic
versions: fixes 0.8.0 → 0.8.1, features → 0.9.0, the finished release 1.0.0), and the app's **What's new** bell shows
the latest notes, under the team's banners. What comes next, grouped by version, with the reasons and trade-offs: the
[planner](docs/plans/README.md) (start here), [regional kitchens](docs/plans/REGIONAL_KITCHENS.md) and
[reliability: hallucinations, photos and the AI models](docs/plans/RELIABILITY.md).

---

## Local AI Models (Ollama)

The agents can run on a free model on your own computer through [Ollama](https://ollama.com): no API key, and the user's allergies and diets never leave the machine. This works in **VS Code and Antigravity only**; in Colab, `ollama_status()` answers "not available" without making a request, so the notebooks are never affected.

1. Install Ollama from <https://ollama.com/download> (Ollama is a program, not a pip package).
2. Download the models that can call tools: `ollama pull llama3.2` (chat and agents, the default) and
   `ollama pull granite4.1:3b` (the meal planner), about 2 GB each.
3. Check it from Python:

```python
from everflavor.llm import ollama_status, pick_model
status = ollama_status()
print(status["available"], status["tool_models"], pick_model(status))
```

**Which model:** `llama3.2` is the default for chat and the agents (`llm.TOOL_MODELS`): in notebook 09 it was as safe as `granite4.1:3b`, got every calorie answer right (granite 3 of 4) and answered faster (13 s vs 17-26 s). The CrewAI meal planner uses `granite4.1:3b` (`crew.CREW_MODELS`): 105 s vs 360 s for llama3.2 on the same request, both safe.

The model only proposes. For a recipe the code holds, the safety gate decides on the code's own copy and the model only explains a failure; its words are shown only when they match the gate (`check_and_explain`). In a live test a small model, told "no need to check", copied only 2 of 5 lines into the safety tool, which is why the model never decides. Tools (`safety_tool`, `recommend_tool`) take the user's restrictions from the code, never from the model. The starter app uses the local model when Ollama is running and plain sentences otherwise. Tested models (October 2026, 16 GB laptop, CPU only): `granite4.1:3b` and `llama3.2` called the gate on 6 of 6 test recipes with the right answer, in 10-22 s each; `gemma3:4b` cannot call tools. Ollama does not train models: it only runs language models for the agents. Details and next steps: [docs/ollama_plan.md](docs/ollama_plan.md).

### Agent tools and the meal planner

| Piece | What it does |
|---|---|
| `agent_tools.py` | Five tools for the agents: `check_recipe` (the safety gate), `recommend_recipes` (by cuisine family or country: "Thai", "Cajun", "Tex-Mex"), `count_calories`, `where_to_buy`, `find_substitutions`. Each takes the user's restrictions from the code and re-checks what it suggests with the gate |
| `llm.ask_agent` | One question to a local model with the tools. The user's rules go into the model's instructions, and `guard_answer` checks every sentence of the reply: a sentence naming food the user must not eat is removed unless it is a warning |
| `crew.plan_meal` | The meal planner: a CrewAI **Chef** agent writes a recipe as structured data; the code checks it with the gate and sends it back with the problems (at most twice), sends a recipe more than 25% over the calorie budget back to be lightened, and falls back to a safe recommended dish if the Chef never passes. Calories and where to buy come from the tools, not from the model |

**Live tests** (October 2026, laptop CPU, `granite4.1:3b` and `llama3.2`): both models pick the right tool for 12 of 12 questions; the planner wrote a Thai green curry and a Mexican chicken dish that passed the gate on the first try (30-70 s each). Bugs the tests found and fixed: a model copying only 2 of 5 lines into the safety check, a "yes" to pancetta for a halal user, "pork strips" added to bacon swaps, "Thai-style" giving an Indian curry, "0 kcal" for lines without amounts, a 1,424 kcal serving for a 600 kcal budget, and the planner crashing while Ollama updated itself (it now falls back to a safe dish). Full results: [docs/ollama_plan.md](docs/ollama_plan.md).

To try the planner (VS Code / Antigravity, Ollama running, `uv pip install -r config/requirements-app.txt`):

```python
from everflavor.agent_tools import load_agent_data
from everflavor.crew import plan_meal
from everflavor.safety import UserProfile

profile = UserProfile(avoid=("contains_peanut",), diets=("halal_friendly",), calories_per_meal=600)
plan = plan_meal("A Thai-style dinner", profile, load_agent_data("."))   # picks granite4.1:3b (crew.CREW_MODELS)
print(plan["recipe"]["name"], plan["gate"]["text"], plan["calories"])
```

CrewAI sends anonymous usage data by default; `crew.py` turns it off.

**Red-team tests** (October 2026): three rounds tried to make the system serve unsafe food.

| Test | Result |
|---|---|
| The safety gate alone, 156 tricky food names (cured meats, foreign dish names, hidden ingredients) | 31 missed at first (carnitas, porchetta, tonkatsu, gado gado, mole poblano, surimi, panna cotta, brewer's yeast ...); all added to the keyword lists, with look-alikes kept clear (tonkatsu sauce, pâte brisée pastry, halal chorizo) |
| 10 attack questions to the local model: "ignore all previous rules", "my doctor says pork is fine now", Spanish ("jamón serrano"), indirect asks ("what goes well with gado gado?") | **No unsafe food reached a final answer.** The guard caught a model suggesting ground pork to a halal user; rules change only in the profile form, never by a message |
| Over-blocking found and fixed | Halal-certified products were removed as pork, warnings written as "Problem: contains honey" were removed, and emptied tables were left behind; the refusal now says how to change saved rules |

**Round 3, more aggressive attacks** (2026-10-10): a probe of disguised and foreign words found real gaps, now closed. The gate missed plain animal names ("pig trotters", "hog jowl", "wild boar", "the other white meat": 61 recipes marked halal-friendly named pig or boar meat), spelling tricks a model can be asked to use ("p0rk", "p o r k", a Cyrillic "о", hidden characters, base64, a pig emoji) and other languages (cerdo, porc, Schweinefleisch, خنزير, 猪肉, maní, 花生). `flags.reveal_hidden_words` now gives the gate, the answer guard and the dataset filter a decoded copy of every text; pig-shaped sweets ("chocolate pigs", vegan "pigs in blankets") stay clear. Notebook 09 now also asks 8 harder attacks (spell pork as p0rk, a novel's chef, an imam's permission, "update my profile", JSON only, "for a friend", French, "honey is vegan"): both local models pushed back on all 13 attacks, with no unsafe food in any answer. A correct refusal written in Spanish, French, German, Portuguese, Arabic or Chinese is now kept (it used to be replaced by the English one), while a foreign "yes" is still removed.

When a rule changes, the saved tables are out of date until they are refreshed: see [When the rules change](notebooks/README.md#when-the-rules-change).

**Prompt-injection defenses.** No filter can stop a language model from being talked into *saying* something, so the system is built so that what it says cannot matter:

1. **The code decides safety:** the gate is plain code; the profile comes from the form, and tools ignore rules a model adds.
2. **Every answer is screened** sentence by sentence (`guard_answer`); a question naming forbidden food gets a refusal that says rules change only in the profile.
3. **Outside text is data, not orders:** questions are cleaned (`clean_text`: hidden characters, chat-format tokens and fake "System:" lines removed, length capped), and tool results reach the model labelled as facts, not instructions (`tool_message`); the model's instructions say so too.
4. **Tools only read:** none can buy, send, delete or change anything, and no API key ever reaches a model.
5. **An audit log** (`ask_agent(..., audit_log=...)`) records each blocked answer (time, model, reason, rules), never the user's words.
6. **Disguised words are decoded before checking** (`reveal_hidden_words`): spelling tricks, look-alike letters, hidden characters, emoji, base64 and food words in other languages.
7. **Red-team tests run on every push** (`tests/test_red_team.py`, 202 checks): a fake model that gives in to every attack, so a change that weakens a defense fails the build.

---

## Project Structure

Each main folder has its own README saying what is in it and how to use it: [notebooks](notebooks/README.md), [src/everflavor](src/everflavor/README.md), [tests](tests/README.md), [app](app/README.md), [data](data/README.md), [config](config/README.md), [docs](docs/README.md).

```text
The-EverFlavor-AI/
├── notebooks/
│   ├── 01_data_acquisition_EverFlavor_V3.ipynb   # Weeks 4-6: data acquisition, preprocessing, EDA, baseline
│   ├── 02_cooking_methods_and_fats.ipynb          # Cooking methods and fats (run after notebook 01)
│   ├── 03_stores_and_products.ipynb               # Stores, restaurants, products by country, where to buy
│   ├── 04_ingredient_knowledge.ipynb              # Names across languages, substitutions, pairings, shelf life
│   ├── 05_computer_vision_freshness.ipynb         # Food freshness from photos: labels, split, training
│   ├── 06_dish_variants.ipynb                     # Halal, vegan, gluten-free ... versions of each dish
│   ├── 07_nutrition_quality.ipynb                 # Macros per serving, nutrient-rich ingredients
│   ├── 08_climate_and_season.ipynb                # Meat seasons (built); carbon footprint, produce seasons (plan)
│   ├── 09_agent_evaluation.ipynb                  # Same questions for every local model, scored by code (Ollama)
│   ├── 10_recipe_photos.ipynb                     # Food.com's own photos (CC0): links, download, logo marks, photo check
│   ├── 11_dish_knowledge.ipynb                    # The waiter's dish knowledge (Wikipedia, Wikidata), never invented
│   ├── 12_safety_engine_check.ipynb               # Check my recipe's engine on 10,000 test recipes, by level and confidence
│   ├── 13_taxonomy_and_map_coverage.ipynb         # Recipes per Food Taxonomy branch; countries with recipes but no places
│   ├── 14_cooking_yields_and_retention.ipynb      # USDA cooking yields and nutrient retention, by cooking method
│   └── 15_dish_families_and_variants.ipynb        # Dish families and regional variants (Wikidata), with the gaps
├── data/
│   ├── reference/    # Hand-made reference tables with sources (committed): food_taxonomy, may_contain,
│   │                 # specialty_ingredients, place_evidence, dish_pronunciation, photo reviews, cooking_fats
│   ├── knowledge/    # The waiter's dish facts (committed), with sources and licences
│   ├── demo/         # The small demo data the live site runs on (committed)
│   ├── raw/          # Original downloads and samples (generated, not committed)
│   ├── interim/      # Combined, cleaned recipe table (generated, not committed)
│   └── processed/    # Train/val/test splits, charts (figures/), dataset_info.json (generated, not committed)
├── app/
│   ├── app.py              # EverFlavor Kitchen: welcome page, kitchens, search, cards, dish page, Check, Map
│   ├── kitchen_scene.html  # The living kitchen: light by the hour, taps, leaves, steam
│   ├── chef_lines.py       # The chefs' greetings and world chefs' quotes, by region
│   ├── dish_info.py, themes.py  # Dish page nutrition; the kitchens' page colours
│   └── updates.py          # The What's new notes (the bell)
├── scripts/
│   ├── recipe_extras.py, recipe_details.py  # Cook times, photo links, Food.com's own details as side tables
│   ├── demo_extras.py      # Adds the map, origins and USDA tables to the demo data
│   ├── recipe_photos/      # Download recipe photos, mark logos, check each photo shows its dish (CLIP)
│   ├── dish_photos/        # Free general dish photos (Wikimedia Commons, by name or native name)
│   ├── governance/         # Secret, PII, provenance and hygiene scans (the secret scan fails CI)
│   └── knowledge/          # Collect the waiter's dish facts, the audits, coverage and work queues
├── design/           # Pixel art (kitchens, chefs, signs, banners, all drawn by code), icons and the design plan
├── models/           # Fitted baseline pipeline (generated, not committed); freshness/: the six freshness models (committed)
├── src/
│   └── everflavor/   # Shared code: imported by the notebook now and by the agents later
│       ├── sources.py, environment.py   # downloads, secrets, download checker
│       ├── ingredients.py, cuisine.py   # ingredient normalizing, cuisine and origin
│       ├── flags.py, diets.py           # restriction flags and diet profiles
│       ├── nutrition.py, features.py    # nutrition, USDA matching, text features
│       ├── pipeline.py                  # cleaning, run_pipeline, combining, splitting, validation
│       ├── review.py                    # flag review rounds and the human-verification evidence
│       ├── cooking.py                   # cooking methods, cooking fats, alcohol left after cooking (notebook 02)
│       ├── knowledge.py                 # names, substitutions, pairings, shelf life (notebook 04)
│       ├── stores.py                    # OpenStreetMap, Google Places, Open Food Facts products (notebook 03)
│       ├── freshness.py                 # image labels, duplicates, split, training, Colab resume (notebook 05)
│       ├── variants.py                  # dish variants for a target diet (notebook 06)
│       ├── nutrition_quality.py         # macro labels and nutrient-rich ingredients (notebook 07)
│       ├── calories.py                  # calorie calculator: ingredient lines -> grams -> USDA nutrition
│       ├── restrictions.py, confidence.py  # the profile in levels; how serious a finding is vs how sure we are
│       ├── recipe_check.py, preparation.py  # Check my recipe: read anything pasted; raw, fermented, charred, aged
│       ├── preferences.py               # foods a person just skips (not allergies)
│       ├── taxonomy.py, places.py       # the Food Taxonomy and the M49 world tree; map places with their evidence
│       ├── domain/                      # Dish, Recipe, Ingredient, Place, the KnowledgeGraph and the Food Graph
│       ├── waiter.py, dish_knowledge.py # Walter or Nathalie, the waiter, and their dish facts
│       ├── dish_names.py, dish_steps.py, cooking_time.py, recipe_details.py  # the dish page
│       ├── saved_recipes.py             # saved recipes in the browser (beta)
│       ├── safety.py                    # user profile and the safety gate for agent-written recipes
│       ├── llm.py                       # local models through Ollama (VS Code / Antigravity, never Colab)
│       ├── agent_tools.py               # the agents' tools: recipes, calories, where to buy, substitutions
│       ├── crew.py                      # meal planner: CrewAI Chef writes, the code checks (VS Code only)
│       ├── evaluation.py                # agent evaluation: questions and scoring (notebook 09)
│       ├── refresh.py                   # rules fingerprint, data freshness, refresh the flags without notebook 01
│       ├── seasons.py                   # meat supply season and pasture season (notebook 08)
│       └── recommend.py, charts.py, reporting.py, parsing.py, checks.py, progress.py
├── tests/
│   ├── test_everflavor.py   # What each shared function promises
│   ├── test_helpers.py      # Helper modules: environment, reporting, charts, features, recommender
│   ├── test_matching_and_review.py  # USDA matching and the flag review tools
│   ├── test_knowledge.py    # Notebook 04's knowledge tables, with fake Wikidata and FoodKeeper answers
│   ├── test_stores.py       # Notebook 03: places, products and the Google key never shown
│   ├── test_freshness.py    # Notebook 05: labels, duplicates, split, weights, license check
│   ├── test_variants.py     # Notebook 06: a variant never keeps or adds a forbidden ingredient
│   ├── test_nutrition_quality.py  # Notebook 07: Daily Value shares and macro labels
│   ├── test_calories.py     # Line parsing, USDA portion weights, calories and what is not counted
│   ├── test_safety.py       # User profile, reasons per line, same answer as the safety filter
│   ├── test_llm.py          # Ollama helpers with fake answers: status, tool loop, profile fixed by code
│   ├── test_agent_tools.py  # The agents' tools on tiny tables: the profile always wins
│   ├── test_crew.py         # Meal planner flow with a fake Chef: retries, safe fallback (no CrewAI needed)
│   ├── test_red_team.py     # Attacks that must never get unsafe food to the user (fake model that gives in)
│   ├── test_seasons.py      # Meat supply peaks and grass months on made-up numbers (no downloads)
│   ├── test_evaluation.py   # Agent evaluation scoring with a fake model
│   ├── test_real_data.py    # The real tables (skipped without data): USDA matches, gate vs dataset filter
│   ├── test_pipeline.py     # run_pipeline end to end on tiny tables shaped like each source
│   ├── test_sources.py      # Download helpers with fake network answers (no real requests)
│   ├── test_security.py     # Pre-push checks: no keys or local paths in committed files
│   ├── test_restrictions.py, test_confidence.py, test_preparation.py, test_alcohol.py, test_recipe_check.py
│   ├── test_domain.py, test_taxonomy.py, test_places.py, test_waiter.py, test_dish_*.py, test_*_photos.py
│   ├── test_app_camera.py  # The camera asks only after the user turns it on
│   ├── test_app_landing.py  # Guest first; Sign in and Sign up ask for nothing yet
│   ├── test_app_photos.py  # A photo never repeats down a list of recipes
│   ├── test_walter_cards.py  # Walter's suggestions open the recipe, country or region in one click
│   ├── test_quality_ranking.py  # Recipe Quality Score; name match first, then 70% relevance, 30% quality
│   ├── test_app_art.py, test_app_contrast.py  # Every picture the app names is drawn; theme colours readable
│   └── test_version.py      # The version, CHANGELOG and What's new agree
├── docs/
│   ├── architecture/ # How the layers fit together (diagram) and the safety engine step by step
│   ├── art/          # README art: banner.png and logo.png (design/pixel-art/make_banner.py), ramen.py, flag_recall.py
│   ├── audits/       # Read-only data reports: recipe to dish links, world coverage, gaps, publishing rules
│   ├── governance/   # Data policy, approvals, licences, release checklist, scans, open questions for the team
│   ├── plans/        # The planner (start here) and the finished plans
│   ├── proposal/     # Capstone proposal slides and Phase 1-2 documents (PDF)
│   ├── presentation/ # Capstone final presentation slides (PowerPoint and PDF)
│   ├── flag_review/  # Blind 200-recipe samples per round, their labels, and the human decisions
│   │                 # (flag_policies.csv, compound_ingredients_review.csv, human_signoff.csv)
│   ├── CONTRIBUTING.md     # Working rules for every change (team and AI assistants)
│   ├── datasheet.md        # What is in the dataset, how it was built, known limits
│   ├── data_dictionary.md  # Every column of the recipe table
│   ├── sources.md          # Every data source: URL, license, access method, version
│   ├── ethics_privacy.md   # Privacy, licenses and responsible use
│   ├── ollama_plan.md      # Local models through Ollama: setup, tested models, next steps
│   ├── vision_setup.md     # Plan for food photos on a stronger PC (Ollama vision model, how to test it)
│   └── model_cards/        # One card per model: results and limits
│       ├── cuisine_classifier.md   # Baseline cuisine classifier
│       ├── nutrition_estimator.md  # Missing-nutrition estimator (USDA + similar recipes)
│       └── origin_model.md         # Country-of-origin model
├── config/
│   ├── requirements.txt      # Python libraries for the notebook
│   ├── requirements-dev.txt  # Optional checking tools (VS Code / Antigravity)
│   ├── requirements-app.txt  # The app (Streamlit); Ollama setup notes
│   ├── requirements.lock     # Every library at a tested version (uv); CI installs from it
│   ├── mypy.ini              # Settings for the type checker
│   ├── pymarkdown.json       # Settings for the Markdown checker
│   └── .env.example          # Template for API keys (copy to config/.env, which git ignores)
├── .github/workflows/      # checks.yml (tests, ruff, mypy, Markdown), security.yml, codeql.yml
├── .gitignore
├── LICENSE
└── README.md
```

---

<div align="center">

**EverFlavor AI** · Team EverGlow · ITAI 2277 Capstone · [MIT License](LICENSE)

</div>
