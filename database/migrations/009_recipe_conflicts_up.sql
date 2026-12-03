-- 009 up: conflicts between two sources of one recipe, and which value is shown (the conflict matrix of the
-- foundation-first brief, med27-coder, 2026-12-03). Nothing is ever chosen automatically:
-- - Measurement: sources of different tiers, the higher tier is shown and the other kept (recipe_field_ranked);
--   the same tier, both are kept and a conflict is recorded.
-- - Time: both values are kept with their sources; a difference over 50% needs a person's review.
-- - Origin, history, culture: both claims kept with their citations; always a person's review (the multi-origin
--   dish policy for origins).
-- A conflict is closed as "kept_both" (no choice made) or, by a person through a review (005), "resolved" or
-- "dismissed". A conflict is never deleted.
BEGIN;

CREATE TABLE recipe_conflicts (
    id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    recipe_id       uuid         NOT NULL REFERENCES recipes (id) ON DELETE RESTRICT,
    field_name      varchar(100) NOT NULL,
    position        integer      NOT NULL DEFAULT 0,
    conflict_kind   varchar(30)  NOT NULL,
    source_a        uuid         NOT NULL,
    source_b        uuid         NOT NULL,
    value_a         text         NOT NULL,
    value_b         text         NOT NULL,
    minutes_a       numeric,                  -- a time conflict: each value in minutes, when it is one value
    minutes_b       numeric,
    needs_review    boolean GENERATED ALWAYS AS (
        conflict_kind IN ('origin', 'history', 'culture')
        OR (conflict_kind = 'time' AND minutes_a > 0 AND minutes_b > 0
            AND greatest(minutes_a, minutes_b) > 1.5 * least(minutes_a, minutes_b))) STORED,
    status          varchar(30)  NOT NULL DEFAULT 'open',
    review_id       uuid REFERENCES reviews (id) ON DELETE RESTRICT,
    created_at      timestamptz  NOT NULL DEFAULT now(),
    resolved_at     timestamptz,
    CONSTRAINT fk_recipe_conflicts_source_a FOREIGN KEY (source_a, recipe_id)
        REFERENCES recipe_sources (id, recipe_id) ON DELETE RESTRICT,
    CONSTRAINT fk_recipe_conflicts_source_b FOREIGN KEY (source_b, recipe_id)
        REFERENCES recipe_sources (id, recipe_id) ON DELETE RESTRICT,
    CONSTRAINT chk_recipe_conflicts_two_sources CHECK (source_a <> source_b),
    CONSTRAINT chk_recipe_conflicts_kind CHECK (conflict_kind IN (
        'measurement', 'time', 'servings', 'ingredients', 'instructions', 'temperature', 'origin', 'history',
        'culture')),
    CONSTRAINT chk_recipe_conflicts_status CHECK (status IN ('open', 'kept_both', 'resolved', 'dismissed')),
    -- open has no closing date; every closed conflict has one, and a choice (resolved, dismissed) has a person
    CONSTRAINT chk_recipe_conflicts_closed CHECK (
        (status = 'open' AND resolved_at IS NULL)
        OR (status = 'kept_both' AND resolved_at IS NOT NULL)
        OR (status IN ('resolved', 'dismissed') AND resolved_at IS NOT NULL AND review_id IS NOT NULL)),
    -- a conflict that needs a person cannot be closed by keeping both without one
    CONSTRAINT chk_recipe_conflicts_reviewed CHECK (status = 'open' OR NOT needs_review OR review_id IS NOT NULL)
);

CREATE INDEX idx_recipe_conflicts_recipe ON recipe_conflicts (recipe_id, status);
CREATE INDEX idx_recipe_conflicts_open ON recipe_conflicts (status) WHERE status = 'open';

CREATE FUNCTION recipe_conflicts_no_delete() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'deleting a recipe conflict is not allowed: conflicts are preserved';
END $$;

CREATE TRIGGER trg_recipe_conflicts_no_delete BEFORE DELETE ON recipe_conflicts
    FOR EACH ROW EXECUTE FUNCTION recipe_conflicts_no_delete();

-- every current value with its source tier and its rank (1 = the highest tier for that field and position);
-- a page shows rank 1 and can list the rest. Two rank-1 values from different sources are a same-tier conflict.
CREATE VIEW recipe_field_ranked AS
SELECT f.id, f.recipe_id, f.field_name, f.position, f.field_value, f.quantity, f.unit, f.review_status,
       s.id AS source_id, s.source_name, s.source_tier, s.source_url, s.citation, s.retrieved_at,
       rank() OVER (PARTITION BY f.recipe_id, f.field_name, f.position ORDER BY s.source_tier) AS tier_rank
FROM recipe_field_sources f
JOIN recipe_sources s ON s.id = f.source_id
WHERE f.review_status NOT IN ('superseded', 'rejected') AND s.source_tier < 5;

COMMIT;
