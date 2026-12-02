-- 002 down: removes regions. Run only after 003 down (places sit in regions).
BEGIN;
DROP TABLE IF EXISTS regions;
DROP FUNCTION IF EXISTS regions_check();
COMMIT;
