-- 005 up: reviews, their history and citations; and the rule that a disputed place needs a human review.
-- reviews: one human decision about one atlas object (a cuisine image, a dish origin, a shared origin, a native food,
--   a region assignment). It may name the item in docs/governance/needs_human_review.md that it answers.
-- review_history: every status change, written by trigger; rows can never be changed or deleted, so a decision is
--   never overwritten. A review itself can never be deleted, only withdrawn.
-- citations: which sources back which atlas object, with the evidence tier of that use.
BEGIN;

CREATE TABLE reviews (
    id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    review_type  varchar(50)  NOT NULL,
    entity_type  varchar(50)  NOT NULL,
    entity_id    uuid         NOT NULL,
    review_item  integer,                 -- the number in needs_human_review.md, when there is one
    status       varchar(30)  NOT NULL DEFAULT 'open',
    reviewer     varchar(255),            -- a GitHub account or the team's name, never an e-mail address
    notes        text,
    decided_at   timestamptz,
    created_at   timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT chk_reviews_type CHECK (review_type IN (
        'cuisine_image', 'dish_photo', 'dish_origin', 'shared_origin', 'native_food', 'region_assignment',
        'disputed_place', 'culinary_region', 'story', 'recipe')),
    CONSTRAINT chk_reviews_entity CHECK (entity_type IN (
        'region', 'place', 'culinary_region', 'dish', 'dish_origin', 'family', 'story', 'image', 'recipe')),
    CONSTRAINT chk_reviews_status CHECK (status IN ('open', 'approved', 'rejected', 'needs_fix', 'withdrawn')),
    -- a decision has a person and a date; an open review has neither
    CONSTRAINT chk_reviews_decided CHECK (
        (status = 'open' AND decided_at IS NULL)
        OR (status <> 'open' AND decided_at IS NOT NULL AND reviewer IS NOT NULL)),
    CONSTRAINT chk_reviews_reviewer_not_email CHECK (reviewer IS NULL OR reviewer NOT LIKE '%@%'),
    CONSTRAINT chk_reviews_item CHECK (review_item IS NULL OR review_item > 0)
);

CREATE INDEX idx_reviews_status ON reviews (status);
CREATE INDEX idx_reviews_entity ON reviews (entity_type, entity_id);
CREATE INDEX idx_reviews_type ON reviews (review_type);

CREATE TABLE review_history (
    id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    review_id  uuid NOT NULL REFERENCES reviews (id) ON DELETE RESTRICT,
    old_status varchar(30),
    new_status varchar(30) NOT NULL,
    changed_by varchar(255),
    notes      text,
    changed_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX idx_review_history_review ON review_history (review_id, changed_at);

-- every new review and every status change is written to the history
CREATE FUNCTION reviews_log() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'INSERT' OR NEW.status IS DISTINCT FROM OLD.status THEN
        INSERT INTO review_history (review_id, old_status, new_status, changed_by, notes)
        VALUES (NEW.id, CASE WHEN TG_OP = 'UPDATE' THEN OLD.status END, NEW.status, NEW.reviewer, NEW.notes);
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER trg_reviews_log AFTER INSERT OR UPDATE ON reviews
    FOR EACH ROW EXECUTE FUNCTION reviews_log();

-- the history is append-only, and a review is withdrawn, never deleted
CREATE FUNCTION refuse_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION '% on % is not allowed: review decisions are never overwritten or removed',
        TG_OP, TG_TABLE_NAME;
END $$;

CREATE TRIGGER trg_review_history_append_only BEFORE UPDATE OR DELETE ON review_history
    FOR EACH ROW EXECUTE FUNCTION refuse_change();
CREATE TRIGGER trg_reviews_no_delete BEFORE DELETE ON reviews
    FOR EACH ROW EXECUTE FUNCTION refuse_change();

CREATE TABLE citations (
    id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type   varchar(50) NOT NULL,
    entity_id     uuid        NOT NULL,
    source_id     uuid        NOT NULL REFERENCES sources (id) ON DELETE RESTRICT,
    evidence_tier smallint    NOT NULL,
    citation_note text,
    created_at    timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT chk_citations_entity CHECK (entity_type IN (
        'region', 'place', 'culinary_region', 'dish', 'dish_origin', 'family', 'story', 'image', 'recipe')),
    CONSTRAINT chk_citations_tier CHECK (evidence_tier BETWEEN 1 AND 3),
    CONSTRAINT uq_citations UNIQUE (entity_type, entity_id, source_id)
);

CREATE INDEX idx_citations_entity ON citations (entity_type, entity_id);
CREATE INDEX idx_citations_source ON citations (source_id);

-- a disputed place always points to its human review
ALTER TABLE places
    ADD CONSTRAINT fk_places_review FOREIGN KEY (review_id) REFERENCES reviews (id) ON DELETE RESTRICT,
    ADD CONSTRAINT chk_places_disputed_reviewed CHECK (NOT is_disputed OR review_id IS NOT NULL);

COMMIT;
