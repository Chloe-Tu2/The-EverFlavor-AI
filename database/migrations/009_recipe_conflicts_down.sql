-- 009 down: removes recipe conflicts and the ranked view (run 010 down first). The trigger that stops deletions
-- is dropped before the table. Rolling back erases recorded conflicts: export recipe_conflicts first.
BEGIN;
DROP VIEW IF EXISTS recipe_field_ranked;
DROP TRIGGER IF EXISTS trg_recipe_conflicts_no_delete ON recipe_conflicts;
DROP TABLE IF EXISTS recipe_conflicts;
DROP FUNCTION IF EXISTS recipe_conflicts_no_delete();
COMMIT;
