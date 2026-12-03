-- 008 down: removes the recipe values and their provenance (run 009 and 010 down first).
-- The guard trigger stops deletions, so it is dropped before the table. Rolling back erases sourced values: export
-- recipe_field_sources first.
BEGIN;
DROP TRIGGER IF EXISTS trg_recipe_field_sources_guard ON recipe_field_sources;
DROP TABLE IF EXISTS recipe_field_sources;
DROP FUNCTION IF EXISTS recipe_field_sources_guard();
COMMIT;
