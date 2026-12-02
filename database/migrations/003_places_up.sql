-- 003 up: places, the countries, territories and other areas of the atlas. Never hidden: a territory or a disputed
-- area is shown like a country, with a status badge.
-- Placement is geographic (the M49 region a place sits in), never a political statement. Political status lives in
-- its own columns: `place_type` and `political_status` say what the place is, `parent_place_id` only which state
-- administers it, and neither changes where the place sits in the culinary atlas. A disputed place must point to a
-- human review (the constraint is added by 005, once the reviews table exists).
BEGIN;

CREATE TABLE places (
    id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    code             varchar(50)  NOT NULL UNIQUE,
    name             varchar(255) NOT NULL,
    iso_alpha2       char(2)      UNIQUE,
    iso_alpha3       char(3)      UNIQUE,
    m49_code         char(3)      UNIQUE,
    wikidata_qid     varchar(20)  UNIQUE,
    place_type       varchar(50)  NOT NULL,
    political_status text,
    is_disputed      boolean      NOT NULL DEFAULT false,
    parent_region_id uuid NOT NULL REFERENCES regions (id) ON DELETE RESTRICT,
    parent_place_id  uuid REFERENCES places (id) ON DELETE RESTRICT,
    population       bigint,
    source_id        uuid NOT NULL REFERENCES sources (id) ON DELETE RESTRICT,
    source_reference text,
    review_id        uuid,   -- the human review behind a disputed place (foreign key added in 005)
    created_at       timestamptz  NOT NULL DEFAULT now(),
    updated_at       timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT chk_places_type CHECK (place_type IN (
        'country', 'territory', 'dependency', 'special_administrative_region', 'overseas_region', 'disputed_area')),
    CONSTRAINT chk_places_disputed_type CHECK (place_type <> 'disputed_area' OR is_disputed),
    CONSTRAINT chk_places_iso2 CHECK (iso_alpha2 IS NULL OR iso_alpha2 ~ '^[A-Z]{2}$'),
    CONSTRAINT chk_places_iso3 CHECK (iso_alpha3 IS NULL OR iso_alpha3 ~ '^[A-Z]{3}$'),
    CONSTRAINT chk_places_m49 CHECK (m49_code IS NULL OR m49_code ~ '^[0-9]{3}$'),
    CONSTRAINT chk_places_qid CHECK (wikidata_qid IS NULL OR wikidata_qid ~ '^Q[0-9]+$'),
    CONSTRAINT chk_places_population CHECK (population IS NULL OR population >= 0),
    CONSTRAINT chk_places_not_own_parent CHECK (parent_place_id IS NULL OR parent_place_id <> id)
);

CREATE INDEX idx_places_region ON places (parent_region_id);
CREATE INDEX idx_places_type ON places (place_type);
CREATE INDEX idx_places_disputed ON places (is_disputed) WHERE is_disputed;

-- a place sits in an M49 sub-region or intermediate region (levels 2 and 3), never in World or a continent alone
CREATE FUNCTION places_check() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    region_level smallint;
BEGIN
    SELECT level INTO region_level FROM regions WHERE id = NEW.parent_region_id;
    IF region_level NOT IN (2, 3) THEN
        RAISE EXCEPTION 'place % must sit in an M49 sub-region or intermediate region, not level %',
            NEW.code, region_level;
    END IF;
    NEW.updated_at := now();
    RETURN NEW;
END $$;

CREATE TRIGGER trg_places_check BEFORE INSERT OR UPDATE ON places
    FOR EACH ROW EXECUTE FUNCTION places_check();

COMMIT;
