-- 006 down: removes dish origins and dishes.
BEGIN;
DROP TABLE IF EXISTS dish_origins;
DROP TABLE IF EXISTS dishes;
DROP FUNCTION IF EXISTS dish_origins_check();
COMMIT;
