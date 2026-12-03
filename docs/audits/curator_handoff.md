# Curator handoff (2026-12-02)

Read this first in a new session, then [atlas_health.md](atlas_health.md), [review_impact.md](review_impact.md) and [release_readiness.md](release_readiness.md). From `scripts/knowledge/atlas_health.py`; the history is in `data/knowledge/atlas/atlas_health_history.jsonl`. **Audit only.**

## Generated at

- Date: 2026-12-02
- Time: 20:34
- Git commit: 0e6e175+work (compared with f646794+work, 2026-11-30)

## Current status

- Branch: recipes/walter-and-health
- Campaign: Q1. Regional source discovery (the first on the campaign scoreboard, in the planner's order)
- Version: 0.8.0
- Release readiness 0.8: 9 of 9 conditions done
- Release readiness 0.9: 2 of 10 conditions done
- Release readiness 1.0: 3 of 3 coverage targets met; the rest wait on reviews

## Headline

- Coverage: 70.7%
- UN members with a dish: 163 of 193
- Atlas debt: 3.1 per country
- Regional debt: 116 countries
- Story debt: 26 countries
- Campaign: Q1. Regional source discovery
- Blocked by: source (a second free regional source (Wikidata links few dishes, item 36))

## Atlas debt

- Current debt: 530 (3.1 per country)
- Debt change: no change
- Top debt categories:
  1. no culinary region: 116 countries, 348 points
  2. one dish only: 28 countries, 56 points
  3. no story: 26 countries, 52 points
- Highest-debt regions (per country):
  1. Oceania / Polynesia: 8.5
  2. Oceania / Melanesia: 8.0
  3. Oceania / Micronesian Region: 6.0

## Coverage

- world culinary coverage (%): 70.7
- Africa coverage (%): 54.8
- Oceania coverage (%): 35.2
- countries with a dish: 171
- UN members with a dish: 163
- Change since the last run: no change

## Representation

- dish families and categories: 711
- country pages: 168
- region pages: 30
- countries with three dishes or more: 130
- Change since the last run: no change

## Enrichment

- entries with a story: 2759
- entries with a Wikidata origin: 4194
- Walter coverage score: 3.75
- Change since the last run: no change

## Preservation

- Indigenous traditions tracked: 6
- Indigenous candidates: 30
- Indigenous candidates reviewed: 0
- reviewed cultural facts: 0
- Change since the last run: no change

## Governance

- Review items open: 31
- Review items added since the last run: 1
- Review items answered by a person: 13 (items 21, 24, 28, 29, 30, 32, 33, 34, 36, 37, 40, 42, 43)
- Change since the last run: review items answered 12 -> 13

## Work completed since the last snapshot

- 608c0e8 Recipe debt in numbers and a Wikibooks Cookbook audit: evidence for review item 44
- 35dee39 World Explorer becomes the Find recipes search; back to three tabs so each icon sits on its tab
- cd8eca5 World Explorer tab: UN M49 region to country, then its dishes and their checked recipes
- 7222784 Recipe levels 0-6 and validation flags in the recipe debt audit; new priority order
- f54b335 One world tree for the World Explorer: UN M49 on top, our food regions under it
- 7c3897e One bubble: the chat moves into the waiter's bubble, the chef's button is removed
- db2bed5 Atlas geography schema for 1.0: PostgreSQL migrations with rollbacks, citations and reviews
- 43cf234 Chat with the chef, step 2: the bubble above Walter's, drawing chat.py's replies
- af16b2c Recipe debt phase 0: 1,649 of 3,869 dishes have a recipe, none complete; review item 44
- d08346d Chat with the chef, step 1: chat.py back end with rules router and red-team tests
- 3eddce7 Record the Q3 photo review sheet's provenance in data/knowledge/README.md
- 4fc0b76 Q3 phase 1: review pages and answer sheet for the 65 'no photo' candidates
- ee826f7 Q3 phase 0: 65 Commons photo candidates for dishes of 27 'no photo' countries, queued for review
- 45b979c Apply review item 43: 'instance of' links to known families; 516 dishes gain a family link
- d3b9d04 Q4: 231 dishes are a Wikidata 'instance of' a known family; review item 43
- e31a74c Apply review item 42: 694 dishes' versions from their own article; 'its versions' 250 -> 944
- b7947c5 Walter debt phase 0: Variations sections could answer 'its versions' for 769 dishes (item 42)
- 04ac157 v0.8.0: Atlas Foundations
- 0266f43 Dish photo review by Eva and Chloe recorded and linked; 0.8 is 8 of 9
- 4381ffd Start-up data check, data packs, and a README that says where we are
- 5bc42de Check my recipe reads the saved household weights: peak memory 2.1 GB to 1.1 GB
- 8dfb19c Photo apply links kept photos to recipes; the last engineering step for 0.8
- 9e00004 Team review kit: how-to guide, per-number photo sheet, one set of answer words
- 9662046 Numbered dish photo review pages; apply reads contact_sheet_review.csv
- d55224f Cuisine photo review finished: 86 kept, shown with credit; 0.8 is 7 of 9
- f2aa38a Record Eva's cuisine photo review
- 61ae33f Bump actions/dependency-review-action from 5.0.0 to 5.0.1
- 72f4775 Bump astral-sh/setup-uv from 10.3.3 to 10.4.0
- 392c4f7 Bump the codeql group with 2 updates
- cc829fb Q2b: measure other-language Wikipedias as a story source; review item 41
- bf55845 Q1: measure the countries' own cuisine pages as a second regional source
- 6f53e7f Hagelslag listed under the Netherlands; a release countdown; Oceania complete
- 03685cf Apply review items 24, 28, 29, 30, 36, 37 and 40; Oceania reaches 35%
- 019e352 Sprint 6: refresh the health reports after item 21, pin the place tree size, changelog
- ee04ed2 Sprint 6, pipeline blind spots: Monaco, San Marino and Liechtenstein enter the fetch; pick sheets
- 70c7f21 Review item 21 answered: the landing page shows breadth and depth
- 5b0d17b Campaign completion criteria; Q1 first, F Southern Africa active again
- bb8945b Campaign states: A exhausted, G manual country research, D in maintenance, C active
- 22999d5 Sprint 5, weak regions: nine more countries in Wikidata's origin targets
- fe6d38d Apply review items 33 and 34: the intro story rule and Wikidata culinary regions
- 077ae25 Review items 33 and 34: dry-run evidence, and debt decisions ranked first
- cd60996 Landing page: how many dishes the app works with right now
- 30cb2cd Overnight curator reports: campaign A candidates, story, family and regional source research
- bb29c35 Multi-origin dish policy: a dish counts for every sourced origin country
- 1e376d3 Continuous handoff: curator handoff page, debt history, quality campaigns, session routine
- 5ed4cd9 Atlas health and atlas debt: the five measures, gaps per country, release readiness
- 707dd19 Campaign review aids: empty-country evidence packets, Walter score per country, review impact
- b21a0d0 Planner: atlas campaigns run apart from version numbers
- 3f42cce Planner: 0.8.x atlas campaigns, one region per release, and the atlas charter
- 3ea34d4 Review item 31: how the place tree treats Taiwan, Hong Kong and Macau
- 3444b71 Planner: 0.8 work merges into main as it is verified; the team tries main before the release
- d396c96 Review aids: risk-sorted cuisine photos, ranked facts, empty-country backlog, Walter's five questions
- ca18df7 0.8.0 work: store locator first step (ZIP search, nearest places, place card)
- 4840936 0.8.0 work: cuisine photo fallbacks, the UN country count beside ours
- 692ecb2 0.8.0 work: related dishes in Check my recipe, 23 map cuisine tags, exact coverage counts
- e18337f Sprint 4, coverage recovery: Wikipedia categories for weak countries, sprint reports and review gates
- 84a4e9a Sprint 3, coverage recovery: 69 more countries and three scores per country
- 732ed71 Sprint 2: Oceania and Indigenous foods, atlas metrics and region pages
- 874cb31 Rerun dish families and country pages for the atlas sprint dishes
- 419420c Atlas sprint: 169 dishes and 75 foods from 74 more countries, Africa first
- af16781 v0.7.2: the Food Graph on dish pages, Open in maps, coverage as the headline metric
- df931e2 Fix the Middle East overlap: the kitchen follows the place tree's food regions
- 2152ccc Re-plan 0.8.0 around coverage and images; move chef chat to 0.9.0
- 8a7e830 Add docs/architecture: the layers today, with the safety engine page
- 74041c2 Add world culinary coverage, the headline metric (levels 1-3 per country)
- 84d3afc Add the maintenance sprint audits: hygiene, strict provenance, queues, graph validation
- 3b9163c Report the approved photo fetch and a first check by eye
- e9689d4 Add a README for everflavor.domain, and fix a blank line in the secret scan report
- f297068 Check that every data file records its provenance, and fill the gaps
- f05656d Governance sprint: secret scan in CI, PII audit, data policy and approval workflow
- 18faa3c Content quality sprint: approved image queue, completeness projection, taxonomy validation
- 805b352 Add the Global Culinary Atlas audit: coverage by the UN's world regions
- b2ea9d9 Link recipes named for a dish's flavour correctly, and put every recipe in the Food Graph
- f89a0ea Quality sprint: dish completeness score, image audit, and coverage reports
- 30d1aeb Give the map a cuisine tag for 27 more countries, from Wikidata and OpenStreetMap
- f9ca4bf Audit recipe quality: what each recipe has and lacks, by source
- 0c5fea0 Write the waiter's context, discovery paths and map preparation from the Food Graph
- 4c61901 Link recipes by the cleaned dish name, as the recipe cards do
- a455008 Audit world coverage and build the expansion backlog, Europe first (read-only)
- 4141145 Audit how recipes link to dishes, and count the recipes per dish
- 405d809 Planner: the data and coverage work asked for on 2026-11-21, in order
- 5de043c Read allergen words in Spanish, French and Italian (policy P26, proposed)
- 8a0bde6 Bump google/osv-scanner-action/osv-scanner-action from 2.7.0 to 2.7.1
- 0f4b864 Check a Wikipedia link by its host, not by the text inside it (CodeQL incomplete URL sanitization)
- 0a5297e Graph activation: a version leads to its sibling versions, versions keep their own Wikidata country, Explore shows version counts
- d660e25 Fix the live site's AttributeError at start-up: the fresh-code reload ran in two sessions at once
- ea33804 The app reads the Food Graph: graph services, the family line on search results, dishes by family in Explore
- ffc327a The Food Graph: World down to a recipe in one graph, and Dish family / Versions / More like this on the dish page
- 1434c80 The knowledge graph reads the dish families (related dishes); notebook 15 splits groupings from families
- a95746a Notebook 15: dish families and regional variants from Wikidata, with the members EverFlavor does not have yet
- add20d8 Notebook 14: USDA cooking yields and nutrient retention, by cooking method, and the knowledge-asset list
- 6bcf275 Planner: the order of work after 0.7.2 (foundations first), and My Cookbook named in the app README
- a6547eb Changelog: one Changed heading in Unreleased; Open in maps listed under Added
- 846d5aa 0.7.2: "Open in maps" on the Map's place cards (the place's pin on OpenStreetMap, with directions)
- 635b56c 0.7.2 repair: the closed sidebar's arrow becomes a clear "Your profile" button in the theme's button colour
- 3d5f713 0.7.2 repair: serve the kitchen scenes as files the browser keeps, so a kitchen change sends 11 KB, not 1-1.5 MB
- 23ead5b Phase 1 step 1: the domain entities (Dish, Recipe, Ingredient, Place) and the KnowledgeGraph, built from today's tables
- 2194516 Phase 1: the ingredient-merge review sheet for a teammate (36 groups, 79 names), with how to review it
- 8a76797 README banner and logo: the waiters and the chefs as the app shows them now
- d885083 Roadmap phase 0 finished: "Checked against", a typed result, roadmap severity names, seven profile groups, rum cake
- 975f9c4 0.7.1: version, CHANGELOG, What's new notes with the team's banners, and READMEs that match the app
- abd66c2 Recipe parsing: write the "to taste" pattern with single spaces (closes the last CodeQL ReDoS alert)
- 09bc89d Recipe parsing: fix the three CodeQL polynomial-ReDoS alerts on pasted ingredient lines
- e966a61 Dev tools: ruff 0.17.5 in the lock and at least 0.17.5 in requirements-dev (replaces Dependabot #14)
- ee5b6a2 Photos: a regional source that finds Commons photos by the dish's native name (Wikidata), with its tests
- e516ce3 Live site: reload the project's modules after a deploy instead of failing with an ImportError
- 2ac9f1c Explorer: 'Pick a place in the country first' instead of 'Pick a within the country first'; data README lists demo/
- 54eecbe Live site: the map, Explore by place and the nutrition estimate work on the demo data
- 21e22f9 Lock: tornado 6.6.1 and opentelemetry 1.45.2, fixing two advisories the OSV scanner found today
- 9001ad9 Clear the editor's 4 type notes: the mypy in VS Code (1.15, bundled) and CI's (2.4) now agree
- e21db9f Map: a Visit their website button and a one-tap copy of the address on each place card
- a4aad12 One confidence scale for the map too; charred and aged foods; estimated nutrition for a pasted recipe
- baf46fa Notebook 13, Food Taxonomy and map coverage; the 38 recipe countries the tree lacked, added
- 5ec1dab Notebook 12, Safety engine check; notebooks grouped by stage; fewer false findings from the steps
- fcc5b7d Walter names the main finding: the most serious, the surest first, in the back end's own words
- 744c26e Profile in four groups: Safety, Beliefs and values, Cooking preferences, Sensitivities and goals
- e9393c1 Alcohol setting: one level whatever the reason, cooked-in and extracts as the person's choices
- 7770735 Preparation risks: raw or undercooked, fermented, and foods the steps bring in, shown as How it's made
- 1dba2a1 Severity signs in pixel art instead of emoji: stop sign, warning diamond, caution triangle, info and green circles
- 6c1638f Confidence levels: how sure a finding is, kept apart from how serious it is
- 5cff422 Profile in levels: allergies to goals, each with its severity; notebooks rebuilt with the new flag rules
- 8c53bbc Food Taxonomy, Explore by place, and Check my recipe as a safety assistant
- 16400ee Fetchers: Openverse, knowledge, recipe photos and table scripts use the shared helper
- 1bdd7c3 Fetchers: shared fetch_tools helper (retries, Retry-After, atomic writes); cleaner Commons credits
- fb65c7b Map, steps 2-5: Greater Houston, the recipe -> ingredient -> store link, place cards with evidence
- 31a5de4 Recommender finds recipes for strict diets; brand names and dishes raise their hidden allergens
- 9145c53 Bump the codeql group with 2 updates
- 69a0213 Dependabot: update CodeQL's init and analyze steps together, so the scan never runs with two versions
- 562da62 Bump astral-sh/setup-uv from 10.3.0 to 10.3.3
- 1034603 Bump actions/setup-python from 7.0.0 to 7.1.0
- 05e67bd Spell checker: accept British spelling and the image libraries' names, so pixel_banners.py shows no notes
- 4990c0b Map, step 1: every place's diet and cuisine claims carry an evidence level and a reason
- 2e489a5 App: dish page tabs, waiter choice, cards that sell the food, "I can't eat" in two tabs
- fad9366 Recipes: Food.com's own prep and cook times, servings and four more nutrition facts; regional cookware; foods you don't eat; two waiters
- 09cfff4 Art: Walter and Nathalie from the team's waiter sheets, chef packs round 2, the banners as pixel art
- 8e92267 Art: Moroccan and Mexican chef packs, faces evened out, the team's banners in What's new
- 6756d31 Art: the team's chef packs replace the Classic and Chinese chefs; their banners cut one by one
- b4bb2f1 Walter: six tones for how he tells facts, picked in Settings, on his panel or by asking
- 9f50e6c Knowledge: China by region and province, Mexico by state; wrong Mexican regions fixed
- 366a5e9 README draft: Walter, saved recipes in the browser, and the feedback links
- 243eb0b README: a pixel-art banner and logo drawn from the app's own art
- 8fdd015 Knowledge review: 65 focus dishes pre-reviewed, rules from what the review found, sentence splitting fixed
- 8b24508 Walter: an injection test set (71 questions) and a tighter question screen
- 73a25d3 Walter: optional retelling by the local AI (opt-in, experimental), checked before it is shown
- dda2320 Saved list: show recipe names as plain text (backups can come from others: no links or markup)
- 2d40d85 Saved recipes stay in the browser (beta): remembered across visits on this device
- 08fbed5 Knowledge: fold in the story run (History/Origin/Culture sections) and the new Wikidata facts
- d27eb49 Knowledge: also collect who first made a dish, where, and what it was based on (Wikidata)
- 505f8e3 Walter on the dish page: insight card, Tell me more, Ask Walter; his style in Settings
- afd7578 Walter, the AI waiter: skills, presets and security layer (rules first); placeholder art
- 11999ed App: Beta badge and notice; Report a bug / Suggest a feature in Settings and the footer
- b6d1390 Waiter knowledge notebook: fun facts sorted by topic, "more fun facts" on request, story sections
- fb7e877 Waiter knowledge: collect dish facts from open data for the countries and regions the app shows
- 97e3fc2 Add Streamlit app dependencies
- b57749a CI installs the checking tools pinned to the lock; three spots typed for the stricter pandas-stubs 3.1.0
- e82d090 oauthlib 4.0.0 -> 4.0.1: fixes GHSA-3jp2-3mrg-2vxc (High, CVSS 8.5), found by the osv-scanner check
- feda2f8 Bump google/osv-scanner-action/osv-scanner-action from 2.6.0 to 2.7.0
- 7748a27 Kitchen settings bug fixed (your pick wins, kept after a refresh); not-food photo filter; round-8 photo review; planner
- 6fc93bc Security phase 1 finished: Ruff fixes after each edit, /check command, deny list, HTML review; 12 round-7 photos turned down
- b01908e Openverse as a second source of dish photos (free licences only), with near-copy checks and cleaner-photo upgrades
- f0cea51 Notebook 11 is now notebook 10 (no notebook 10 ever existed; the numbers run 01-10)
- 6d8a82c Photo search rounds 3-6: 1,526 more recipes; 61.8% of recipes now show a photo
- 6fa58ec osv-scanner: accept chromadb's four server-side advisories until 2026-12-31, with the reasons
- d700192 Security, phase 1: Dependabot, osv-scanner, dependency review, CodeQL, Actions pinned by commit, ruff's security rules
- 0f39948 Notebooks 02-04 rerun on the 2026-10-25 country labels; pip and nbclient in the requirements
- 46d15be Notebook 11: sections 6 (does each photo show its dish? CLIP check) and 7 (photos of the dish in general from Wikimedia Commons), off by default, so anyone can rerun the whole photo pipeline
- 7e0b7f3 CI: pin setup-uv to v10.3.0 (the action has no v10 tag)
- 916e28e uv is the main installer: a lock file with every library at a tested version, a photo-tools list, CI installs with uv
- ee3293a Photo search round 2: 1,430 more recipes (593 dish names at the 0.06 cutoff); 61.1% of recipes now show a photo; Wikimedia Commons listed as a source; notebook 11 status updated
- c733ca6 Dish photo search: stricter cutoff (clip_score 0.06) and a prune step that took 2,101 weaker round-1 photos out; plan notes on other sources and Gemini's free tier
- 00a6dbb Archive the no-photo picture's history (concept, base versions, size sheet) and prune repeat images from older art rounds (archive 23 MB to 12 MB)
- b740450 No-photo cards show the 64 px skillet pixel art (med27-coder's pick, from their Gemini concept) at exactly 2x
- 695b06f No-photo picture drafts from med27-coder's Gemini concept: a cast-iron skillet as flat pixel art at 48, 64, 96, 128 and 150 px
- 077dd83 No-photo pixel art: size option (64, 96, 128 px drafts) and a rounder spatula paddle
- 9c2c65b No-photo pixel art redrawn at 64 px from the photo's measured layout (pan with lugs, turner under spatula)
- 407f2e7 Photo plan: Food.com check hides 445 of 111,613 photos (0.4%); dish search round 1 gives 9,385 recipes a Commons photo
- 9e0897f Draft: the no-photo picture as pixel art traced from the photo, with one-pixel outlines drawn once per border
- 1e71e22 No-photo cards show a real photo (CC0, StockSnap) instead of the pixel art; the photo check scores in pieces and keeps its text vectors
- 018bd9e Dish photo search: verify, search and curate stages for recipes without a photo (free Commons licences only, with credit)
- 6b2999c Ignore docs/plans/local/ (plans kept on this computer only)
- a275afe Check tab speaks plain English (no rule names, codes or raw lists); recipe photos get alt text; plans for chat with the chef and a real store locator
- 0598e34 Front end, professional pass: a first-visit setup, a safety summary, trust badges, filters, saved recipes, and clearer empty and checked states
- d71b997 Notebook 11 section 5 run: 111,614 Food.com photos downloaded, 303 hidden as logos or icons
- 0379a91 Photo check can start while a download is still running, and a later run only embeds the new photos
- a71ee2b Planner: the team checklist, the four gates before the merge into main, and a draft of the 0.7.1 README
- 5b5f962 Recipes with no photo show a pixel-art "Cooking up a picture..." card: a wooden spoon and a fork crossed over a steaming pan
- 7771564 Photo plan: another free-photo round for CulinaryDB dishes, and a pixel-art "Cooking up a cool picture..." placeholder for recipes with no photo
- 70df3b3 Photo plan: the Food.com download is paused at 74,277 of 111,803; steps to finish it when we return
- 366b7d4 Second round of free dish photos: 712 more dishes for 4,066 photo-less recipes (8 turned down on review); the script can extend a round
- 4b756f3 The app shows Food.com recipes' own photos once notebook 11 has them (only where a recipe has no photo; logo marks and the image check apply); the photo check runs on that set with PHOTO_SET=foodcom
- 6e386a1 Notebook 11 run (sections 1-3): 111,803 Food.com recipes (51.3%) have a photo of their own in the CC0 dataset
- 6a70524 Kaggle's new access_token file is ignored and refused by the commit hook, like kaggle.json
- 61470fc The commit hook refuses kaggle.json (the Kaggle API key) anywhere in the project, besides .gitignore
- 263aca2 Notebook 11 (prepared, not run): Food.com's own recipe photos from a CC0 Kaggle dataset, joined by recipe number
- 9817846 Fix: a recipe card no longer fails when notebook 01's photo check is missing for a recipe (pd.NA)
- 0f7f45c Map tab, how to say 65 dish names, photos that do not show their dish hidden
- ee84960 Country model stays inside a recipe's broad area (Caribbean no longer becomes Mexico); notebook 01 saves dish names, cook times and photos
- fe978e4 Editor checks agree with CI, a commit hook runs ruff and mypy, and dish-photo links are checked
- 0f16689 Free photos of dishes in general for recipes without their own (327 dishes from Wikimedia Commons, 33,260 recipes), labelled as such; a review file turns wrong ones down
- c312d94 Fix the editor's type errors in the app and the extras script (pandas filters typed)
- 3948253 Chef quotes from chefs across the world (13, each checked against an interview or a reliable page), each kitchen quoting its own region's chefs
- 64a8ec7 Phone profile button, "Checked for you" on every card, compact cards, estimated times, logo photos hidden
- 3b5710d Recipe photos downloaded (37,665, ignored by git); scripts kept; logos found by image hash (Food Network on 866 recipes)
- ce70415 Photos shown whole; the welcome points phone users to Your profile; a re-plan of what clearly improves the app
- dee05a3 All regions is the default: the search box says so, Browse by region gets Show all regions, the demo's cuisine list starts at All
- 68f8134 Plan: dish pronunciation, measured on 221 dishes (native names 97%, recordings 27%), a reviewed table
- 12d7e3c Plan: recipe photos shown whole, kept in the full data, logos and wrong photos hidden (RECIPE_PHOTOS.md)
- efca65a The chef stands in the kitchen above the tabs again, on every screen; a quote's source closes its sentence
- 1c17896 Landing page: the promise, one button into the app, how it works and how we check
- e936d4b Plan: the README links the cooking demo video; the map opens from its own Map tab (later)
- f07ef79 Plan: release the 0.5.2 work with the landing page, map and dish page as 0.7.1; README updates planned
- a87d89c Dish page and cook-time estimator: each step's time, pan or pot, method and ingredients
- 39dd888 Recipe cards: the cooking steps in a closed section, and a YouTube search link for the dish
- 32dd1f7 The chef greets in the kitchen's own language and shares a tip, a dish fact or a chef's quote
- bab8d7c Tidy up: archive the art the app no longer loads, refresh the design and planning docs
- 22c2b62 Show each dish's own name: clean_title() takes the poster's words off a recipe title
- 0fa4144 Data rule: open or research-use datasets (research project), the current recipe sources stay; no scraping
- 51685f9 One search box and Browse by region; open data only as the rule for new data
- d2b1924 Cuisines by country: a Country list that opens the region's kitchen, and country-label fixes
- fdb99b8 One Classic kitchen with four lights: Morning, Night and Basil are no longer separate kitchens
- 28c9508 Middle Eastern woman cook: a rounded hijab wrapped under the chin, after the reference photos
- 73f5b43 Middle Eastern woman cook: the hijab frames her face instead of covering it
- 286ae1b Middle Eastern woman cook made from the team's own chef, so she matches their style
- 5296c0a Middle Eastern woman cook in more detail, after photos of women chefs in a hijab
- 847d933 Middle Eastern woman cook as a professional cook: plain hijab, chef jacket, apron, four hijab colors
- c85dd41 Woman cooks for the four regions, and a Your chef choice in Settings
- 3b99202 Regional chefs from the team's references, and a frying-egg loading screen
- eba56de Kitchen time of day: pick it in Settings, or allow the kitchen to follow your clock
- 62d894c The living kitchen: v5 kitchens in the app at the visitor's hour, with lights, leaves, steam and wobbles
- 40f627e v0.5.1: release, counting all the work up to now (kitchen art v5 with day and night, archive, references, data plan)
- 688774d Archive the v5 build-step sheets and the title card test
- f65152e Unlit lanterns by day: dark grey glass and matte red paper, with lantern photo references
- ba8ee7c Day and night: lamps off in the morning and afternoon, lit at evening and night
- 1d237d4 Day and night: a real morning look, an afternoon version, and the window sun moves with the hour
- 13385f3 Day and night for the v5 kitchens: morning, evening and night versions of each
- 08a000f Keep v5 as the kitchen art; move the v6 work to future-works; plan more data for the models
- df143f4 Peel the light halo off the Saffron Market pieces; compare v5 with the new team-sheet version
- d8fafc2 Recut the Saffron Market pieces by blob, so none are cut off or carry background
- 05c9243 Cut the Saffron Market sheet into chefs, title sign and props; briefs for matching sheets per kitchen
- e699a2d Add the team's second Saffron Market concept and their color references to the kitchen notes
- 0d7de03 Add real-kitchen references for the next art pass, with a few changes per kitchen
- 986458f Add a title test page: four ways to place the title on the traced kitchens, on computers and phones
- 27fa870 Add a lighting pass to the traced kitchens: warm light from lanterns, windows and fire, shaded edges
- 2f0dd77 Archive the pixel-art versions v1 to v4 with labels and progress sheets; keep the concept art and v5
- a9cf8f7 Draft: the four kitchens traced object by object from the team's originals, keeping their angles
- d932be7 WIP kitchens: rug patterns stay on the rug, plants with leaf shapes; follow-ups for the next session in the planner
- 5206338 Draft: the team's four full kitchens recreated in code; originals kept with the sign text painted out
- f93a5ce Add Foundry multi-agent workflow sample
- 26b59cb Draft: the concept sheet recreated in code (four kitchens and four chefs), as close to 1:1 as code allows
- 7a45270 v0.5.1 (draft): Chinese and Moroccan kitchens, and the planner for 0.6.0 (kitchens, reliability, UI)
- eff0c45 v0.5.1 (draft): the concept sheet's layout, ready for the team's own art; code-drawn art archived
- 6475cb1 v0.5.1 (draft): cuisine kitchens from the concept art, photo credits and placeholder, design folder reorganized
- f903880 v0.5.1 (draft): version numbers, changelog, and a What's new bell in the app
- 167ff6c Project setup from the Kepler project: key and user-data guards, CLAUDE.md, recommended extensions
- 41c03da Concept UI: a kitchen you can touch, readable pixel fonts, disclaimer and contributors footer, 30x faster clicks
- 7cf7c6d Concept UI: kitchen visible (title on a sign, chef in the scene, panel only around the tools), Settings at the top, tab icons fixed, front-end plan
- 0e0e0ef Concept UI: pixel icons instead of emoji (tabs, settings knob, recipe stats, chef's results), bigger chef, icon ideas doc
- bed6af7 Concept UI: chosen allergy and diet tags use the theme's button color (dark text was on brown)
- 7f458b1 Concept: pixel-art kitchen UI with a chef guide and color themes (for the team to review)
- 8a2db6c Added Dev Container Folder
- 003e86d Add lightweight demo dataset for Streamlit deployment
- 85e72f1 Fix vegan filtering and recipe safety checks
- 7576b79 Fix recipe recommendations and improve EverFlavor UI
- 26f4756 Style recipe cards with cooking game theme
- 63287ee Add cooking game theme to EverFlavor UI
- 0790968 Update title and caption for EverFlavor app
- 7ec829c Freshness final test: the 6 models scored once on the test split (fish 87.4%, produce 98.8%)
- 00e240a Freshness: fish seed 1 retrained under the new best-epoch rule (macro F1 0.60 -> 0.87); a failed download no longer stops notebook 05
- 09ccc65 Freshness: first Colab results recorded; best epoch chosen among good epochs only; notebook 05 cleaned
- 2054210 Notebook 05 checks the computer it runs on: memory, free disk, every graphics card, and whether it can train
- 1517676 Notebook 05 runs in VS Code and Antigravity as in Colab: PyTorch installed when training is on, NVIDIA or Apple GPU used, no loader crash on macOS
- ab83121 freshness: training sampler weights as a list (type-correct with torch installed; same sampling)
- ee4fa08 Notebook 05: choose groups and seeds to train (quick first run); training runs on Windows too (no loader processes there)
- 8b8c37c Notebook 05: local run with the new cells (same split); run time with saved hashes (23 min -> 14 s on reruns)
- f12bf93 Notebook 05 ready for Google Colab: results on Drive, resumable training, cached duplicate check, results zip
- da51712 Review fixes: refresh steps and claims in notebook 01, consistent classifier and origin figures, guard comment lists its languages
- 6c52e49 Docs accuracy pass: README figures, notebook text, model cards; small code tidy
- 1e17d82 Notebook 09 after the fixes: 0 problems in 66 answers (granite calories 3/4 -> 4/4); README check count
- 4f0dfb3 Harder attack tests and fixes, fast flag refresh, llama3.2 as default, review fixes
- b8a1b2f Real-data tests, agent evaluation notebook 09, Hugging Face names keep restriction words
- 7547fa0 Training data: hand-check the most-used USDA matches, stricter automatic matching, accuracy by group
- 5e71955 Privacy doc: drop the note on why the repo is not encrypted
- e5a9cd1 README: check count (345)
- dc948e3 Protect future user data: git ignores profiles, chat history and audit logs; privacy rules for the app
- 81704c7 Rerun notebook 01 with the new food names; run time noted at the top of every notebook
- 357dc0f READMEs: Week 7 status, which notebooks need 01, new data folders, agents not yet on the app page
- ff23045 Guard: keep helpful sentences (halal-certified chorizo, 'replaces ...'), split sentences correctly
- 86b6739 Prompt-injection defenses and a red-team test suite on every push
- f088c95 Red-team round: 31 missing food names added to the gate; guard over-blocking fixed
- bc83395 Model tests: granite4.1:8b (better recipes, 3-4x slower), tev1 is not a tool model; photo PC setup plan
- 99f9e19 CrewAI meal planner: the Chef writes, the code checks, retries, lightens and falls back
- 0ac18aa Recipe tool: country and regional styles (Thai, Cajun, Tex-Mex); calories tool never says 0 kcal
- 72f7b0a Notebook 05: drop the misleading 'missing notebook 01 outputs' check (it needs none)
- 23ec29a Agent tools (calories, where to buy, substitutions), answer guard, CrewAI trial
- 0ec0018 Ollama: the code decides, the model only explains; recommend tool; one model choice; app uses it
- 209f1a8 cspell: words from the meat seasons work
- d2385bb Meat seasons: supply season (USDA ERS) and pasture season (Open-Meteo), no keys
- 6448896 Notebook 08: seafood availability from NOAA species pages; meat supply season vs pasture season
- bbf1f58 Notebook 08: verified public sources for produce, crop, meat, seafood seasons and past weather
- a471280 A README in each main folder; the markdown check covers them
- d97681e Fix CI: tell ruff the oldest supported Python (3.10), pin ruff 0.17, Node 24 actions
- d510eb8 Requirements for the app and Ollama; README section on local models; model cards in docs/model_cards
- 8ec12cd Local models through Ollama for the agents (VS Code / Antigravity, never Colab)
- 509cc0a Starter front end (Streamlit): profile, find recipes, check a recipe
- 99c2f0f cspell: add satay names (satti, sate, Madura, Padang)
- 020195f Satay: only "satay sauce" sets the peanut flag, not a dish named satay
- e983ffe Calorie calculator and safety gate for agents (Week 7); meat look-alikes; rerun notebooks
- 32bdb30 Close allergen-name gaps, safer edge cases, pin the CI runner
- 24cb523 Fix "chilies" -> "chily", clean editor warnings, add a shared spell-check word list
- 413025d Docs: new numbers after the P18 and USDA-match rerun
- 70ef756 Alcohol-free vanilla does not set the alcohol-extract flag
- 998981e Apply policy P18 in the halal rule; avoid processed foods in USDA matches
- ea86bae Notebook 05: add MeatScan (beef) and Fish Eyes FFE photos
- 4b8f73e README: known gaps and next steps after notebooks 06-08
- 4567789 Add notebooks 06-08: dish variants, nutrition quality, climate plan
- b221510 More data for notebooks 03-05; fix the type-check failures in CI
- 7573282 Build notebooks 03 and 05: stores and products, food freshness pipeline
- deee577 Build notebook 04: ingredient names, substitutions, pairings and shelf life
- 0826b2d README: flag accuracy chart, review-loop diagram, color-coded diagrams
- e8a394e Name groups and spellings for every flag, fix round 4 misses and two older bugs
- d93676e Approve P18 halal policy after human review
- 8650895 Score round 4, grid status table, clearer notebook 02 outputs
- 0048839 Upload flag_review_labeled_round4.csv
- 1d08c4d Wine-name groups with accent variants, follow team reviews, rerun notebooks
- 9b95c9b Add files via upload
- bccf850 Update flag policies in CSV for clarity and accuracy
- fb997fa Approve policy P23
- cf85e0e Rerun notebooks 01 and 02, refresh README and docs numbers
- 0868fa4 Fix key leak on network errors, keep joke-named people food, add progress bars and 49 tests
- d4fb20c Never serve pet meat or pet food; more tests, stricter mypy, short_path fix
- ead7431 Count wines named without the word "wine"; record policy approvals
- a5f56ff Add working rules, GitHub checks, alcohol-after-cooking estimate, policies P20-P22
- a1cc616 Add reviewed hidden allergens, approve policies P10-P17 and P19
- 160c0ad Add dietary restriction flags and diet profiles from a worldwide review
- b9ac73e Check Markdown formatting with PyMarkdown and fix what it found
- f8228c7 Update the README for notebook 02, human verification and the planned notebooks
- aaf7697 Add the training plan to the notebook 05 sketch
- 450ac43 Expand the notebook 05 plan to produce, meat, fish and bread
- ea0ea0a Record checked data sources in the notebook 03-05 sketches
- aa28a0b Name notebook 05 as the computer vision pipeline
- 44e4c4e Add planning sketches for notebooks 03, 04 and 05
- 77bb291 Add cooking notebook, meat-type flags and human flag verification
- 0d8d763 Add mypy config and update README structure
- 20f4ee8 Mark internal helpers private, add __all__ and security checks
- 2021e95 Apply function best practices to src/everflavor, add tests
- 4dddb53 Move reusable code into src/everflavor
- 38a5df9 Round 3 flag review, keyword fixes and spot-check guide
- 4f12486 Add country of origin, diet profiles and model cards
- 7350888 Improve restriction flags, add blind flag reviews and Phase 02 docs
- 4cb321b Fill in missing nutrition with USDA data and fix Ruff warnings
- e91cba8 Phase_02_EverGlow_ITAI_2277.pdf
- 42db45b Create .gitkeep
- 026d16a Update README.md by removing unnecessary badges
- ad689d5 Update README with new badges
- f574ad6 Remove image and description from README
- 281705a Update README with ramen art and attribution
- b10b31b Delete src directory
- bb8eb6f Make the ramen aroma lines shiny gold with sparkles
- cdb325b Add gold aroma lines around the ramen bowl
- 50180fd Add ramen bowl art to README and fix chart legend
- 86b2e07 Add download checker, chart style and section dividers to notebook
- 4a8e0cf Redesign README and add dataset docs
- 178995a Merge extra data collection into notebook 01 and number all sections
- 409eaf8 Add note to run notebook 02 before Week 5
- ee55538 Add extra recipe sources and upgrade preprocessing
- 8119afe Make the split safe for small families; hide usernames in paths
- e8bdde9 Fix typos in the data pipeline notebook
- 241fcf5 Organize repo into folders
- 2c44ae7 Run notebook in Colab, VS Code and Antigravity; keep secrets out of git
- d1b28cd Fix data pipeline bugs and rename notebook to EverFlavor
- 76ddb42 upload 01_data_acquisition_EverFavor_V3.ipynb
- ca098a9 Delete notebooks/01_data_acquisition_EverFavor.ipynb
- 4a600da upload 01_data_acquisition_EverFavor.ipynb
- 7320788 Create .gitkeep
- 1a0273a Create .gitkeep
- 251ea6f Create .gitkeep
- 61f2696 Create .gitkeep
- 46e2c35 Create .gitkeep
- d073755 Delete docs directory
- b133164 Create .gitkeep
- 870196f Create .gitkeep
- f029b76 Delete Capstone-Project_Proposal-Idea/Phase_01_EverGlow_ITAI_2277 1.pdf
- 983cc94 Upload Phase_01_EverGlow_ITAI_2277.pdf
- 2ff67b4 Add files via upload
- c6155c3 Add MIT License to the project
- 01b8128 Delete LICENSE
- 0837d86 Fix spelling error in LICENSE file
- 58f1a4b Add MIT License file
- 0963cd9 Enhance README with project details and features
- 47afe62 Add README.md for The-EverFlavor-AI project

## What improved

- review items logged: 43 -> 44
- review items answered: 12 -> 13

## What regressed

- nothing

## Human review required

Priority order (from review_impact.md):

1. Item 33 follow-up: the disputed regions and a check of the linked ones (gate debt, about 20 minutes)
2. Item 21: coverage counting rule and weights (gate 0.8, about 15 minutes)
3. Cuisine photo fallbacks (gate 0.8, about 40 minutes)
4. Items 24, 28, 29, 30: sprint moves, country scores, sprint 4 entries (gate 0.8, about 45 minutes)
5. Photo contact sheets 37 to 108 (gate 0.8, about 90 minutes)

Estimated time for these five: about 210 minutes.

## Blocked work (waiting on a person)

- 0.9: Region pages shown in the app
- 0.9: Indigenous tags reviewed by the rubric (item 26) before the app shows any
- 0.9: At least 100 reviewed dish facts (`data/knowledge/review/focus_review.csv`)

Impact: these hold the 0.8 and 0.9 releases. Suggested resolution: the review order above.

## Recommended next action

If a person is available: review the highest-impact item above.

If running unattended:

- Continue the current campaign as far as its review items allow.
- Quality work Claude can do alone with the most countries: **one dish only** (28 countries; first Samoa, The Bahamas, Curaçao, Malawi, Mauritania, Zambia, Barbados, Grenada).
- Regenerate the audits, atlas health and review impact; prepare evidence packets.

## Final question

How much more of the world's food culture can EverFlavor represent, explain and preserve now than before this run? Coverage, representation, enrichment, preservation and governance above; the atlas debt per country says whether quality kept up.
