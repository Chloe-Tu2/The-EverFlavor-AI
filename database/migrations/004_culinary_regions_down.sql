-- 004 down: removes culinary regions.
BEGIN;
DROP TABLE IF EXISTS culinary_regions;
DROP FUNCTION IF EXISTS culinary_regions_check();
COMMIT;
