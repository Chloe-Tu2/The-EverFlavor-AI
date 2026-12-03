"""Apply every migration and the seed on a throwaway PostgreSQL, try to break each rule, roll back, apply again.

    uv run --no-project --python 3.12 --with pgserver --with "psycopg[binary]" python database/check_migrations.py database

Needs no installed database: pgserver brings its own PostgreSQL (x86-64 Windows, Linux or macOS). Exits 1 on a failure.
"""
import sys
import tempfile
from pathlib import Path

import pgserver
import psycopg

DB = Path(sys.argv[1])
UPS = sorted((DB / "migrations").glob("*_up.sql"))
DOWNS = sorted((DB / "migrations").glob("*_down.sql"), reverse=True)
SEEDS = sorted((DB / "seeds").glob("*.sql"))
M49 = "00000000-0000-4000-8000-000000000049"
failures = []


def run_files(conn, files):
    for f in files:
        conn.execute(f.read_text(encoding="utf-8"))
        print("  applied", f.name)


def must_fail(conn, label, sql, params=()):
    try:
        with conn.transaction():
            conn.execute(sql, params)
    except psycopg.Error as e:
        print(f"  refused as it should: {label} ({str(e).splitlines()[0][:90]})")
        return
    failures.append(label)
    print(f"  NOT REFUSED: {label}")


def one(conn, sql, params=()):
    return conn.execute(sql, params).fetchone()[0]


srv = pgserver.get_server(tempfile.mkdtemp(), cleanup_mode="delete")
with psycopg.connect(srv.get_uri(), autocommit=True) as conn:
    print("up:")
    run_files(conn, UPS)
    print("seed (twice, to show it is safe to rerun):")
    run_files(conn, SEEDS)
    run_files(conn, SEEDS)
    regions = one(conn, "select count(*) from regions")
    print("  regions:", regions, "| by level:", conn.execute(
        "select level, count(*) from regions group by level order by level").fetchall())
    if regions != 30:
        failures.append(f"expected 30 M49 regions, got {regions}")
    region = lambda code: one(conn, "select id from regions where code = %s", (code,))

    wiki = one(conn, "insert into sources (source_type, tier, source_name) values ('wikipedia', 3, 'Wikipedia') "
                     "returning id")
    wikidata = one(conn, "insert into sources (source_type, tier, source_name) values ('wikidata', 2, 'Wikidata') "
                         "returning id")
    print("rules:")
    must_fail(conn, "a Wikipedia source filed as tier 1",
              "insert into sources (source_type, tier, source_name) values ('wikipedia', 1, 'x')")
    must_fail(conn, "an M49-level region citing Wikipedia",
              "insert into regions (code, m49_code, name, level, parent_region_id, source_id) "
              "values ('fake', '999', 'Fake', 2, %s, %s)", (region("africa"), wiki))
    must_fail(conn, "a region above its parent's level",
              "insert into regions (code, m49_code, name, level, parent_region_id, source_id) "
              "values ('up', '998', 'Up', 1, %s, %s)", (region("western_africa"), M49))
    must_fail(conn, "a place directly in a continent",
              "insert into places (code, name, place_type, parent_region_id, source_id) "
              "values ('x', 'X', 'country', %s, %s)", (region("africa"), M49))
    nigeria = one(conn, "insert into places (code, name, iso_alpha2, iso_alpha3, m49_code, place_type, "
                        "parent_region_id, source_id) values ('nigeria', 'Nigeria', 'NG', 'NGA', '566', 'country', "
                        "%s, %s) returning id", (region("western_africa"), M49))
    must_fail(conn, "a disputed place with no human review",
              "insert into places (code, name, place_type, is_disputed, parent_region_id, source_id) "
              "values ('d', 'Disputed', 'disputed_area', true, %s, %s)", (region("northern_africa"), M49))
    review = one(conn, "insert into reviews (review_type, entity_type, entity_id, review_item) "
                       "values ('disputed_place', 'place', gen_random_uuid(), 31) returning id")
    one(conn, "insert into places (code, name, place_type, is_disputed, political_status, parent_region_id, "
              "source_id, review_id) values ('d', 'Disputed', 'disputed_area', true, 'disputed', %s, %s, %s) "
              "returning id", (region("northern_africa"), M49, review))
    print("  a disputed place with its review: accepted")
    must_fail(conn, "a culinary region backed only by Wikipedia",
              "insert into culinary_regions (code, place_id, name, source_id) values ('n', %s, 'North', %s)",
              (nigeria, wiki))
    one(conn, "insert into culinary_regions (code, place_id, name, source_id) values ('ng_north', %s, "
              "'Northern Nigeria', %s) returning id", (nigeria, wikidata))
    must_fail(conn, "an approved review with no reviewer",
              "update reviews set status = 'approved', decided_at = now() where id = %s", (review,))
    must_fail(conn, "a reviewer given as an e-mail address",
              "update reviews set status = 'approved', decided_at = now(), reviewer = 'a@b.c' where id = %s",
              (review,))
    conn.execute("update reviews set status = 'approved', decided_at = now(), reviewer = 'med27-coder' "
                 "where id = %s", (review,))
    history = conn.execute("select old_status, new_status, changed_by from review_history where review_id = %s "
                           "order by changed_at", (review,)).fetchall()
    print("  review history:", history)
    if len(history) != 2:
        failures.append("review history should hold 2 rows")
    must_fail(conn, "editing the review history", "update review_history set new_status = 'rejected'")
    must_fail(conn, "deleting the review history", "delete from review_history")
    must_fail(conn, "deleting a review", "delete from reviews where id = %s", (review,))
    dish = one(conn, "insert into dishes (slug, name, wikidata_qid) values ('jollof-rice', 'Jollof rice', 'Q1') "
                     "returning id")
    ghana = one(conn, "insert into places (code, name, place_type, parent_region_id, source_id) "
                      "values ('ghana', 'Ghana', 'country', %s, %s) returning id", (region("western_africa"), M49))
    conn.execute("insert into dish_origins (dish_id, place_id, origin_type, evidence_tier, source_id) "
                 "values (%s, %s, 'shared', 2, %s), (%s, %s, 'shared', 2, %s)",
                 (dish, nigeria, wikidata, dish, ghana, wikidata))
    print("  a dish with two shared origins: accepted")
    conn.execute("update dish_origins set origin_type = 'primary' where place_id = %s", (nigeria,))
    must_fail(conn, "a second primary origin",
              "update dish_origins set origin_type = 'primary' where place_id = %s", (ghana,))
    must_fail(conn, "an origin's culinary region in another place",
              "update dish_origins set culinary_region_id = (select id from culinary_regions where code = "
              "'ng_north') where place_id = %s", (ghana,))

    print("recipe rules (007-010):")
    recipe = one(conn, "insert into recipes (dish_id, name) values (%s, 'Jollof rice') returning id", (dish,))
    other = one(conn, "insert into recipes (name) values ('Fufu') returning id")
    wikibooks = one(conn, "insert into recipe_sources (recipe_id, source_type, source_tier, source_name, source_url, "
                          "citation, licence, retrieved_at) values (%s, 'community_recipes', 4, 'Wikibooks Cookbook', "
                          "'https://en.wikibooks.org/wiki/Cookbook:Jollof_Rice', 'Cookbook:Jollof Rice', "
                          "'CC BY-SA 4.0', now()) returning id", (recipe,))
    print("  a Wikibooks source at tier 4: accepted")
    must_fail(conn, "a recipe site filed as tier 1",
              "insert into recipe_sources (recipe_id, source_type, source_tier, source_name, retrieved_at) "
              "values (%s, 'recipe_site', 1, 'x', now())", (recipe,))
    must_fail(conn, "a recipe source with no retrieval date",
              "insert into recipe_sources (recipe_id, source_type, source_tier, source_name) "
              "values (%s, 'community_recipes', 4, 'x')", (recipe,))
    must_fail(conn, "a recipe value with no source",
              "insert into recipe_field_sources (recipe_id, field_name, field_value) values (%s, 'servings', '4')",
              (recipe,))
    must_fail(conn, "a recipe value citing another recipe's source",
              "insert into recipe_field_sources (recipe_id, field_name, field_value, source_id) "
              "values (%s, 'servings', '4', %s)", (other, wikibooks))
    value = one(conn, "insert into recipe_field_sources (recipe_id, field_name, field_value, source_id) "
                      "values (%s, 'total_time', '30 minutes', %s) returning id", (recipe, wikibooks))
    must_fail(conn, "editing a recipe value", "update recipe_field_sources set field_value = '45 minutes' "
                                              "where id = %s", (value,))
    must_fail(conn, "deleting a recipe value", "delete from recipe_field_sources where id = %s", (value,))
    must_fail(conn, "a second current value from the same source",
              "insert into recipe_field_sources (recipe_id, field_name, field_value, source_id) "
              "values (%s, 'total_time', '40 minutes', %s)", (recipe, wikibooks))
    conn.execute("update recipe_field_sources set review_status = 'superseded' where id = %s", (value,))
    conn.execute("insert into recipe_field_sources (recipe_id, field_name, field_value, source_id) "
                 "values (%s, 'total_time', '35 minutes', %s)", (recipe, wikibooks))
    print("  a newer reading beside the superseded one: accepted")
    ai = one(conn, "insert into recipe_sources (recipe_id, source_type, source_tier, source_name, retrieved_at) "
                   "values (%s, 'ai_output', 5, 'a model', now()) returning id", (recipe,))
    conn.execute("insert into recipe_field_sources (recipe_id, field_name, field_value, source_id) "
                 "values (%s, 'servings', '4', %s)", (recipe, ai))
    print("  a tier-5 value stored for review: accepted")
    must_fail(conn, "accepting a tier-5 value",
              "update recipe_field_sources set review_status = 'accepted' where source_id = %s", (ai,))
    official = one(conn, "insert into recipe_sources (recipe_id, source_type, source_tier, source_name, "
                         "retrieved_at) values (%s, 'culinary_institution', 1, 'An institute', now()) returning id",
                   (recipe,))
    conn.execute("insert into recipe_field_sources (recipe_id, field_name, field_value, source_id) "
                 "values (%s, 'total_time', '55 minutes', %s)", (recipe, official))
    top = conn.execute("select field_value, source_tier from recipe_field_ranked where recipe_id = %s and "
                       "field_name = 'total_time' order by tier_rank", (recipe,)).fetchall()
    print("  ranked total times:", top)
    if top != [("55 minutes", 1), ("35 minutes", 4)]:
        failures.append("the ranked view should show the tier-1 time first, the tier-4 time kept")
    if one(conn, "select count(*) from recipe_field_ranked where source_tier = 5"):
        failures.append("the ranked view must leave out tier-5 values")
    conflict = one(conn, "insert into recipe_conflicts (recipe_id, field_name, conflict_kind, source_a, source_b, "
                         "value_a, value_b, minutes_a, minutes_b) values (%s, 'total_time', 'time', %s, %s, "
                         "'35 minutes', '55 minutes', 35, 55) returning id", (recipe, wikibooks, official))
    if not one(conn, "select needs_review from recipe_conflicts where id = %s", (conflict,)):
        failures.append("35 vs 55 minutes (over 50%) should need a review")
    must_fail(conn, "a conflict needing review closed as kept_both without one",
              "update recipe_conflicts set status = 'kept_both', resolved_at = now() where id = %s", (conflict,))
    must_fail(conn, "a conflict resolved with no person's review",
              "update recipe_conflicts set status = 'resolved', resolved_at = now() where id = %s", (conflict,))
    must_fail(conn, "a conflict between a source and itself",
              "insert into recipe_conflicts (recipe_id, field_name, conflict_kind, source_a, source_b, value_a, "
              "value_b) values (%s, 'servings', 'servings', %s, %s, '4', '6')", (recipe, wikibooks, wikibooks))
    must_fail(conn, "deleting a conflict", "delete from recipe_conflicts where id = %s", (conflict,))
    conn.execute("insert into recipe_scores (recipe_id, completeness_score, level) values (%s, 80, 4)", (recipe,))
    grade = one(conn, "select grade from recipe_scores where recipe_id = %s", (recipe,))
    print("  a recipe scored 80 at level 4: grade", grade)
    if grade != "Strong":
        failures.append(f"a score of 80 should grade Strong, got {grade}")
    must_fail(conn, "level 5 with a score under 90",
              "update recipe_scores set level = 5 where recipe_id = %s", (recipe,))
    must_fail(conn, "level 6 with no review",
              "update recipe_scores set level = 6, completeness_score = 100 where recipe_id = %s", (recipe,))
    approval = one(conn, "insert into reviews (review_type, entity_type, entity_id, review_item) values "
                         "('recipe', 'recipe', %s, 44) returning id", (recipe,))
    conn.execute("update reviews set status = 'approved', decided_at = now(), reviewer = 'med27-coder' "
                 "where id = %s", (approval,))
    must_fail(conn, "level 6 with an open conflict",
              "update recipe_scores set level = 6, completeness_score = 100, review_id = %s where recipe_id = %s",
              (approval, recipe))
    conn.execute("update recipe_conflicts set status = 'resolved', resolved_at = now(), review_id = %s "
                 "where id = %s", (approval, conflict))
    conn.execute("update recipe_scores set level = 6, completeness_score = 100, review_id = %s where recipe_id = %s",
                 (approval, recipe))
    print("  level 6 after an approved review and the conflict resolved by a person: accepted")

    print("down (with data in every table):")
    run_files(conn, DOWNS)
    left = one(conn, "select count(*) from information_schema.tables where table_schema = 'public'")
    funcs = one(conn, "select count(*) from pg_proc p join pg_namespace n on n.oid = p.pronamespace "
                      "where n.nspname = 'public'")
    print("  tables left:", left, "| functions left:", funcs)
    if left or funcs:
        failures.append("the rollback left tables or functions behind")
    print("up again after the rollback:")
    run_files(conn, UPS)
    run_files(conn, SEEDS)

print("RESULT:", "all good" if not failures else f"FAILURES: {failures}")
sys.exit(1 if failures else 0)
