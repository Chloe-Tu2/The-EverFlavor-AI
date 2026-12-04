# Tests

Each file pins down what one part of [src/everflavor](../src/everflavor/README.md) promises. They use small
made-up tables and fake network answers, so they need **no data, no keys, no internet and no Ollama**, and
run in a few seconds. GitHub runs them on every push.

```bash
python -m pytest tests                     # all of them
python -m pytest tests/test_safety.py      # one file
python tests/test_safety.py                # also works
```

`test_real_data.py` is the exception: it reads the tables the notebooks save, so it runs only where they
are (about 30 seconds) and is skipped on GitHub. Run it after rerunning a notebook.

| File | Checks |
|---|---|
| `test_everflavor.py` | Flags, diets, ingredient names: what each shared function promises |
| `test_helpers.py` | Keys, reporting, charts, features, training weights, the recommender |
| `test_pipeline.py` | `run_pipeline` end to end on tiny tables shaped like each source; refreshing the flags after a rule change (same rules: nothing changes), the rules fingerprint, split files without the refresh-only columns |
| `test_quality_ranking.py` | The Recipe Quality Score (weights add to 100, only checked photos count) and the ranking rule: a better name match always first, then 70% relevance and 30% quality |
| `test_walter_cards.py` | Walter's suggestions are cards: View recipe (the best recipe that passes the profile's checks), Save, Explore country, Explore its food region; the recipe page opens outside his popover |
| `test_app_photos.py` | A photo never repeats down a list of recipes: a repeat shows the no-photo picture; a recipe's own page keeps its photo |
| `test_app_landing.py` | The landing is guest-first: Continue as guest first and primary; Sign in and Sign up ask for nothing while there are no accounts |
| `test_app_camera.py` | The camera is opt-in: drawn only in the Ingredient check after "Turn on the camera", with the why-and-limits note first |
| `test_app_reload.py` | The app's fresh-code reload is safe when sessions start together: the stamp is set under one lock before any project import, and 12 sessions after one deploy all import cleanly |
| `test_sources.py` | Download helpers, with fake network answers |
| `test_matching_and_review.py` | USDA matching (every word counts, no dried or branded food unless asked) and the flag review tools |
| `test_knowledge.py` | Notebook 04's tables, and that every notebook lists all shared modules |
| `test_stores.py` | Notebook 03: places, products, the Google key never shown |
| `test_freshness.py` | Notebook 05: labels, duplicates, split, license check; the duplicate-check cache, training that resumes after a disconnect, the results zip, the safety-first choice of epoch, the system check, the spoiled threshold and the final test |
| `test_variants.py` | Notebook 06: a variant never keeps or adds a forbidden ingredient |
| `test_nutrition_quality.py` | Notebook 07: Daily Value shares and macro labels |
| `test_calories.py` | Line parsing, portion weights, calories |
| `test_food_graph.py` | The Food Graph: node and edge types, every edge with its evidence, variants and families only from notebook 15, related dishes closest first and never for a dish without a family, places up to World, recipes joined, the committed family file loads |
| `test_world_tree.py` | The World Explorer's tree: every taxonomy country placed once, the M49 names match the database seed, places the taxonomy lacks kept with no food region, food regions nested under M49 in the picker |
| `test_recipe_debt.py` | The recipe debt audit: each part checked on its own, levels 0 to 6 each needing the ones below, the score, out-of-range servings and times counted as missing and flagged, only levels 5 and 6 complete |
| `test_wikibooks_cookbook.py` | The Wikibooks Cookbook audit: a page read as written, a range of servings kept as a range, two disagreeing templates listed as a conflict, the measured rule |
| `test_walter_recipe_gaps.py` | Walter's recipe knowledge audit: each recipe question answered only from the best recipe's sourced fields; no recipe, no answer |
| `test_recipe_provenance.py` | Recipe provenance: temperatures read only as the steps state them (cups are not Celsius), doneness needs an internal temperature or a thermometer, every source has a tier and a licence |
| `test_link_check.py` | Link accuracy: only 404 and 410 count as gone, a refused check is not judged, titles read from our links, only http(s) links requested |
| `test_graph_services.py` | The services on the Food Graph: every suggestion with its reason and evidence; a place's dishes by origin, never a food or drink, never a dish whose origin is elsewhere; the waiter's sentences only repeat the graph; cookbook groups; map places by cuisine tag and kind of shop |
| `test_domain.py` | The phase 1 entities: dish ids, a recipe owns its lines but no flags, ingredient risks with their confidence, place claims, dish families and related dishes, every table loads |
| `test_safety.py` | User profile, the gate, same answer as the dataset filter |
| `test_agent_tools.py` | The agents' tools on tiny tables: the profile always wins; a warning when the saved data is out of date |
| `test_crew.py` | Meal planner flow with a fake Chef: retries with the problems, safe fallback, its own model list |
| `test_seasons.py` | Meat supply peaks and grass months, on made-up numbers |
| `test_llm.py` | Ollama helpers with fake answers: the gate decides, the model's words are kept only when they match, tools keep the profile |
| `test_chat.py` | Chat with the chef (`chat.py`): every suggested question answered by the rules with no model, the gate deciding a pasted recipe, "-friendly" labels, the medical line, the profile that a message cannot change, and red-team cases with a model that gives in (two-turn attack, fake assistant turn, cards only from re-checked tool rows) |
| `test_red_team.py` | Attacks that must never reach the user: tricky food names, disguised and foreign words ("p0rk", a pig emoji, cerdo, 猪肉), prompt injection, role-play, "update my profile", hidden instructions in tool results |
| `test_evaluation.py` | Agent evaluation scoring with a fake model: leaks, calories per serving, attacks, saved runs |
| `test_ingredient_merge_review.py` | The ingredient-merge review sheet: only exact Wikidata matches are offered as merges (never loose ones like "thyme sprig" and "mint sprig"), the reviewer's columns are left empty, and names in other languages that miss a flag are reported |
| `test_product_cautions.py` | Brand names and dishes whose name hides an allergen (Snickers, croissant, carbonara): each raises its caution, ordinary words and look-alikes stay clear, and the table only ever adds cautions |
| `test_recommend_diets.py` | The recommender finds recipes for every diet behind many that do not fit, re-checks each one it returns, logs and never prints; `what_blocks` counts as it filters |
| `test_real_data.py` | **The real data** (skipped when it is not on the computer, so on GitHub): the data built with the current rules, USDA calories and matches for common ingredients, the gate and the dataset filter agreeing on 1,000 real recipes for 6 profiles, splits, Hugging Face names keeping words like "groundnut" |
| `test_security.py` | No keys or personal paths in committed files; `.env` and user data (profiles, chat history, audit logs) stay ignored |

**Adding a test:** put it in the file for that module, name it `test_<what it promises>`, and keep it
small enough to read in one go.
