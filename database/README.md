# database: the atlas geography schema (design for 1.0, not used by the app yet)

PostgreSQL migrations for the World Explorer's place tree: World, region, sub-region, country or territory,
culinary region, dish, with every assignment cited and every human decision kept. Written 2026-12-02 from the
team's World Explorer proposal. **The app does not read this database yet:** it still runs on the files in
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
migration and the seed twice, tries 15 writes that break a rule (a Wikipedia source as tier 1, a place directly in
a continent, a disputed place with no review, a reviewer given as an e-mail address, editing the review history, a
second primary origin...), rolls everything back with data in every table and applies it again. Last run
2026-12-02, PostgreSQL 16: every rule held, the rollback left no table or function, and the second apply worked.

## Not here yet

Places and culinary regions are not seeded: the countries come from the M49 country list (to add with its source
row), and the culinary regions from the atlas's reviewed Wikidata regions. Recipe tables wait for the recipe
completion campaign (review item 44); accounts, ratings and comments are 2.0.
