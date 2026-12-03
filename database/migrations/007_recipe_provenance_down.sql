-- 007 down: removes recipe sources and recipes (run 008 to 010 down first).
BEGIN;
DROP TABLE IF EXISTS recipe_sources;
DROP TABLE IF EXISTS recipes;
COMMIT;
