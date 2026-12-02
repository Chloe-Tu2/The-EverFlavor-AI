-- 005 down: removes citations, the review history and reviews, and the disputed-place rule.
-- The append-only triggers are dropped first: they exist to stop deletions, so they must go before the tables do.
-- Rolling back erases recorded decisions: export reviews and review_history first.
BEGIN;
ALTER TABLE IF EXISTS places
    DROP CONSTRAINT IF EXISTS chk_places_disputed_reviewed,
    DROP CONSTRAINT IF EXISTS fk_places_review;
DROP TABLE IF EXISTS citations;
DROP TRIGGER IF EXISTS trg_review_history_append_only ON review_history;
DROP TRIGGER IF EXISTS trg_reviews_no_delete ON reviews;
DROP TABLE IF EXISTS review_history;
DROP TABLE IF EXISTS reviews;
DROP FUNCTION IF EXISTS reviews_log();
DROP FUNCTION IF EXISTS refuse_change();
COMMIT;
