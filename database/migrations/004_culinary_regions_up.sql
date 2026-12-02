-- 004 up: culinary regions, the food areas inside a place (Sicily, Yucatan, Northern Nigeria, Chiloe). A culinary
-- overlay, not political geography: each one cites its source (Wikidata or better, tier 1 or 2; a tier-3 source alone
-- cannot create one, by trigger) and may sit inside a larger culinary region of the same place.
BEGIN;

CREATE TABLE culinary_regions (
    id                uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    code              varchar(80)  NOT NULL UNIQUE,
    place_id          uuid NOT NULL REFERENCES places (id) ON DELETE RESTRICT,
    parent_culinary_id uuid REFERENCES culinary_regions (id) ON DELETE RESTRICT,
    name              varchar(255) NOT NULL,
    description       text,
    wikidata_qid      varchar(20),
    confidence        numeric(3, 2),
    source_id         uuid NOT NULL REFERENCES sources (id) ON DELETE RESTRICT,
    source_reference  text,
    created_at        timestamptz  NOT NULL DEFAULT now(),
    updated_at        timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT chk_culinary_confidence CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 1),
    CONSTRAINT chk_culinary_qid CHECK (wikidata_qid IS NULL OR wikidata_qid ~ '^Q[0-9]+$'),
    CONSTRAINT uq_culinary_name_in_place UNIQUE (place_id, name)
);

CREATE INDEX idx_culinary_place ON culinary_regions (place_id);
CREATE INDEX idx_culinary_name ON culinary_regions (name);

CREATE FUNCTION culinary_regions_check() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    source_tier  smallint;
    parent_place uuid;
BEGIN
    SELECT tier INTO source_tier FROM sources WHERE id = NEW.source_id;
    IF source_tier > 2 THEN
        RAISE EXCEPTION 'culinary region % needs a tier-1 or tier-2 source (Wikidata or better)', NEW.code;
    END IF;
    IF NEW.parent_culinary_id IS NOT NULL THEN
        SELECT place_id INTO parent_place FROM culinary_regions WHERE id = NEW.parent_culinary_id;
        IF parent_place <> NEW.place_id THEN
            RAISE EXCEPTION 'culinary region % and its parent must belong to the same place', NEW.code;
        END IF;
    END IF;
    NEW.updated_at := now();
    RETURN NEW;
END $$;

CREATE TRIGGER trg_culinary_regions_check BEFORE INSERT OR UPDATE ON culinary_regions
    FOR EACH ROW EXECUTE FUNCTION culinary_regions_check();

COMMIT;
