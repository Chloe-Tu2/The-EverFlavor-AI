-- 003 down: removes places. Run only after 004 and 005 down (culinary regions and the review link refer to it).
BEGIN;
DROP TABLE IF EXISTS places;
DROP FUNCTION IF EXISTS places_check();
COMMIT;
