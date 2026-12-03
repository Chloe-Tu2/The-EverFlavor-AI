# database: the atlas geography schema (design for 1.0, not used by the app yet)

PostgreSQL migrations for the World Explorer's place tree: World, region, sub-region, country or territory,
culinary region, dish, with every assignment cited and every human decision kept. Written 2026-12-02 from the
team's World Explorer proposal; the recipe tables (007 to 010) on 2026-12-03 from the foundation-first brief. **The app does not read this database yet:** it still runs on the files in
`data/`. These files fix the structure so hosting (0.9 and 1.0) can load into it later.

## Files

| Migration | Up adds | Down removes |
|---|---|---|
| `001_sources` | `sources`: every source, with its tier (1 UN M49 and ISO 3166; 2 Wikidata, governments, UNESCO; 3 Wikipedia, books, academic, datasets); a type can only have its own tier | `sources` |
| `002_regions` | `regions`: levels 0 World, 1 M49 region, 2 M49 sub-region, 3 M49 intermediate region, 4 a culinary area across countries (Levant); levels 0 to 3 carry their M49 code and cite a tier-1 source; a child sits below its parent | `regions` |
| `003_places` | `places`: country, territory, dependency, special administrative region, overseas region, disputed area; ISO and M49 codes, Wikidata id; political status kept apart from the region a place sits in, which must be an M49 sub-region or intermediate region | `places` |
| `004_culinary_regions` | `culinary_regions` inside a place (Sicily, Northern Nigeria), cited to Wikidata or better; a tier-3 source alone cannot create one | `culinary_regions` |
| `005_reviews_citations` | `reviews` (one human decision; can be withdrawn, never deleted), `review_history` (every status change, written by trigger, append-only), `citations` (which sources back which object, with the evidence tier); a disputed place must point to its review | all three, and the disputed-place rule |
| `006_dish_origins` | `dishes` (identity only) and `dish_origins`: several origins per dish (the multi-origin policy), each with type, evidence tier and source; at most one primary | both |
| `007_recipe_provenance` | `recipes` (one recipe of a dish) and `recipe_sources`: each source of a recipe on the recipe tier scale, 1 canonical (government, UNESCO, academic, culinary institution), 2 structured (Wikidata), 3 editorial (Wikipedia), 4 community (Wikibooks Cookbook, recipe sites and datasets), 5 unsupported (AI output, unsourced, social media, anonymous); the type fixes the tier, and every source has a retrieval date | both |
| `008_recipe_field_sources` | `recipe_field_sources`: every recipe value (ingredients, amounts, servings, prep, cook and total time, steps, step times, temperatures, history, origin) as its source writes it, with that source, which must belong to the same recipe; never edited or deleted (a newer reading is a new row, the old one superseded); a tier-5 value can be stored for review but never accepted | the table and its guard |
| `009_recipe_conflicts` | `recipe_conflicts` between two sources of one recipe, kept with both values; a time difference over 50%, and any origin, history or culture conflict, needs a person's review; only a person (a review, 005) can resolve or dismiss one; never deleted. View `recipe_field_ranked`: each current value with its tier rank, so the higher tier is shown and the others kept | both |
| `010_recipe_scores` | `recipe_scores`: completeness (weighted as in `scripts/knowledge/recipe_debt.py`), provenance, accuracy and overall scores, the grade (Complete, Strong, Partial, Weak, Stub) and the level 0-6; level 5 scores 90 or more; level 6 needs an approved review and no open conflict | the table |

The recipe tier scale (foundation-first brief, med27-coder, 2026-12-03) is separate from the geography tiers of
`sources` (001), which stay as decided. The tier of each recipe source we use is in
`data/reference/recipe_sources.csv` (`recipe_tier`); the Wikibooks Cookbook is tier 4 (med27-coder, 2026-12-03).

Seed `seeds/001_m49_regions.sql`: the 30 rows of the UN M49 hierarchy with their official codes, safe to rerun.
M49's intermediate levels are kept (Sub-Saharan Africa holds Western Africa; Latin America and the Caribbean holds
the Caribbean); the Explorer can skip a level with one choice. Antarctica is left out.

Run the ups in order, the downs in reverse order. Each file is one transaction. The downs erase data, and
`005` down erases recorded review decisions: export `reviews` and `review_history` first.

```bash
for f in database/migrations/*_up.sql; do psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f "$f"; done
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f database/seeds/001_m49_regions.sql
```

## Checked

`check_migrations.py` starts a throwaway PostgreSQL (the `pgserver` package, nothing to install), applies every
migration and the seed twice, tries 28 writes that break a rule (a Wikipedia source as tier 1, a place directly in
a continent, a disputed place with no review, a reviewer given as an e-mail address, editing the review history, a
second primary origin, a recipe value with no source or another recipe's source, editing or deleting a recipe value,
accepting an AI-written value, closing a conflict without the person it needs, level 6 with an open conflict...),
rolls everything back with data in every table and applies it again. Last run 2026-12-03, PostgreSQL 16: every
rule held, the rollback left no table or function, and the second apply worked. On a Windows ARM computer, run it
with `--python cpython-3.12-windows-x86_64-none` (pgserver has x86-64 wheels only).

## Not here yet

Places and culinary regions are not seeded: the countries come from the M49 country list (to add with its source
row), and the culinary regions from the atlas's reviewed Wikidata regions. Accounts, ratings and comments are 2.0.
