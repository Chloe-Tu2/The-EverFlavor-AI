-- 008 up: every recipe value with the source it came from. No field exists without provenance: a value always
-- names one source of its own recipe (with that source's retrieval date and citation, 007).
-- Values are kept as the source writes them ("4-6", "1 hour 20 minutes", "500 g rice"): a range stays a range and
-- nothing is filled in. A list field (ingredients, steps) has one row per item, in order (position).
-- Two sources may give the same field: both rows stay. A value is never edited or deleted (a newer reading is a new
-- row and the old one is marked superseded), so no source silently overwrites another; differences go to 009.
-- A tier-5 source (AI output, unsourced, social media, anonymous) can be stored for review but never accepted.
BEGIN;

CREATE TABLE recipe_field_sources (
    id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    recipe_id        uuid         NOT NULL,
    field_name       varchar(100) NOT NULL,
    position         integer      NOT NULL DEFAULT 0,
    field_value      text         NOT NULL,
    quantity         text,                    -- an ingredient's amount as written ("1/2", "2-3"), when it has one
    unit             varchar(50),
    source_id        uuid         NOT NULL,
    confidence_score numeric(5, 2),
    review_status    varchar(30)  NOT NULL DEFAULT 'unreviewed',
    created_at       timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT fk_recipe_field_sources_source FOREIGN KEY (source_id, recipe_id)
        REFERENCES recipe_sources (id, recipe_id) ON DELETE RESTRICT,
    CONSTRAINT chk_recipe_field_sources_field CHECK (field_name IN (
        'name', 'ingredients', 'measurements', 'servings', 'yield', 'prep_time', 'cook_time', 'total_time',
        'instructions', 'step_time', 'temperature', 'variations', 'history', 'origin')),
    CONSTRAINT chk_recipe_field_sources_position CHECK (position >= 0),
    CONSTRAINT chk_recipe_field_sources_value CHECK (length(trim(field_value)) > 0),
    CONSTRAINT chk_recipe_field_sources_confidence CHECK (
        confidence_score IS NULL OR confidence_score BETWEEN 0 AND 100),
    CONSTRAINT chk_recipe_field_sources_status CHECK (review_status IN (
        'unreviewed', 'accepted', 'rejected', 'superseded'))
);

-- one current value per source, field and position; superseded readings stay beside it
CREATE UNIQUE INDEX uq_recipe_field_sources_current ON recipe_field_sources (recipe_id, field_name, source_id, position)
    WHERE review_status <> 'superseded';

CREATE INDEX idx_recipe_field_sources_recipe ON recipe_field_sources (recipe_id, field_name, position);
CREATE INDEX idx_recipe_field_sources_source ON recipe_field_sources (source_id);

-- a value is never rewritten or removed; only its review status changes
CREATE FUNCTION recipe_field_sources_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'deleting a recipe value is not allowed: provenance is never discarded';
    END IF;
    IF TG_OP = 'UPDATE' AND (NEW.field_value, NEW.quantity, NEW.unit, NEW.source_id, NEW.recipe_id,
                             NEW.field_name, NEW.position)
            IS DISTINCT FROM (OLD.field_value, OLD.quantity, OLD.unit, OLD.source_id, OLD.recipe_id,
                              OLD.field_name, OLD.position) THEN
        RAISE EXCEPTION 'a recipe value is never edited: add a new row and mark this one superseded';
    END IF;
    IF NEW.review_status = 'accepted'
            AND (SELECT source_tier FROM recipe_sources WHERE id = NEW.source_id) = 5 THEN
        RAISE EXCEPTION 'a tier-5 source (AI output, unsourced, social media, anonymous) is review only';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER trg_recipe_field_sources_guard BEFORE INSERT OR UPDATE OR DELETE ON recipe_field_sources
    FOR EACH ROW EXECUTE FUNCTION recipe_field_sources_guard();

COMMIT;
