# Recipe ranking: the Recipe Quality Ranking Rule

How the app orders the recipes that match a search. Decided by med27-coder, 2026-12-03. Code:
`src/everflavor/quality.py` (the score) and `recommend.rank_by_quality` (the order); tests in
`tests/test_quality_ranking.py`.

## The rule

1. **Safety first, always.** Only recipes that pass every check for the profile are shown. The ranking only
   orders recipes; it never hides one and never changes a check.
2. **Search relevance next.** A recipe whose name is the dish searched for comes before one whose name starts with
   the words, which comes before one that only contains them. Quality never lifts a recipe over a better name
   match ("Italian pasta" with no photo stays above "Pasta salad with shrimp" with one).
3. **Then 70% relevance, 30% recipe quality.** Relevance is how close the recipe is to what was asked: the calorie
   target (100 on target, 0 a whole target away), or, under "Quickest" and "Most protein", the share of recipes
   it beats. Among recipes that answer about equally well, the richer one comes first.

The app shows each recipe's score on its card ("Recipe quality 72/100", with what it counts), so the order is
never hidden.

## The Recipe Quality Score (0 to 100)

| Part | Points | Counts when |
|---|---:|---|
| Verified image | 20 | the recipe's own photo passed the photo checks, or the team reviewed the photo of its dish; a placeholder, a generated, an unchecked or a turned-down photo counts 0 |
| Completeness | 30 | 5 each: ingredients, amounts, servings, prep time, cook or total time, instructions |
| Provenance | 25 | the source is documented with a tier (10) and the recipe links to its own page (15) |
| Cuisine mapping | 15 | the source gives the country (10; never a model's or a title word's, review item 45) and names a cuisine (5) |
| Free of conflicts | 10 | the atlas links (`data/knowledge/recipe_geo_links.parquet`) record no conflict for it |

## Later

Popularity and community ratings may join the score after accounts exist; Walter, the World Explorer and
recommendations can read the same score, so every part of the app ranks the same way.
