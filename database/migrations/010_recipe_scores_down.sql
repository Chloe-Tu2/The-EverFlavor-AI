-- 010 down: removes recipe scores (they can be computed again by scripts/knowledge/recipe_debt.py).
BEGIN;
DROP TABLE IF EXISTS recipe_scores;
DROP FUNCTION IF EXISTS recipe_scores_check();
COMMIT;
