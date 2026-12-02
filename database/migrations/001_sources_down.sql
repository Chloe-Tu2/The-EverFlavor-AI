-- 001 down: removes sources. Run only after 002 down (regions and places cite sources).
BEGIN;
DROP TABLE IF EXISTS sources;
COMMIT;
