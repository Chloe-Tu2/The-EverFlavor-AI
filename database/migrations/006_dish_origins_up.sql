-- 006 up: dishes and their origins. A dish may have several origins (the multi-origin dish policy,
-- docs/governance/multi_origin_dish_policy.md): each origin is one row with its type, its evidence tier and its
-- source; "shared" means the source names more than one place, never a choice between them. A dish has at most one
-- "primary" origin. Recipe data (ingredients, steps, times, servings) is the recipe completion campaign's migration,
-- not this one: `dishes` holds only what identifies the dish.
BEGIN;

CREATE TABLE dishes (
    id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    slug         varchar(255) NOT NULL UNIQUE,
    name         varchar(255) NOT NULL,
    wikidata_qid varchar(20)  UNIQUE,
    kind         varchar(30)  NOT NULL DEFAULT 'dish',
    created_at   timestamptz  NOT NULL DEFAULT now(),
    updated_at   timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT chk_dishes_kind CHECK (kind IN ('dish', 'food_or_drink')),
    CONSTRAINT chk_dishes_qid CHECK (wikidata_qid IS NULL OR wikidata_qid ~ '^Q[0-9]+$')
);

CREATE INDEX idx_dishes_name ON dishes (name);

CREATE TABLE dish_origins (
    dish_id            uuid NOT NULL REFERENCES dishes (id) ON DELETE CASCADE,
    place_id           uuid NOT NULL REFERENCES places (id) ON DELETE RESTRICT,
    culinary_region_id uuid REFERENCES culinary_regions (id) ON DELETE RESTRICT,
    origin_type        varchar(30) NOT NULL,
    evidence_tier      smallint    NOT NULL,
    source_id          uuid NOT NULL REFERENCES sources (id) ON DELETE RESTRICT,
    source_reference   text,
    review_id          uuid REFERENCES reviews (id) ON DELETE RESTRICT,   -- the human review, once there is one
    created_at         timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (dish_id, place_id),
    CONSTRAINT chk_origins_type CHECK (origin_type IN ('primary', 'secondary', 'shared', 'traditional')),
    CONSTRAINT chk_origins_tier CHECK (evidence_tier BETWEEN 1 AND 3)
);

CREATE INDEX idx_origins_place ON dish_origins (place_id);
CREATE INDEX idx_origins_tier ON dish_origins (evidence_tier);
CREATE UNIQUE INDEX uq_origins_one_primary ON dish_origins (dish_id) WHERE origin_type = 'primary';

-- a culinary region named for an origin must belong to that origin's place
CREATE FUNCTION dish_origins_check() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    region_place uuid;
BEGIN
    IF NEW.culinary_region_id IS NOT NULL THEN
        SELECT place_id INTO region_place FROM culinary_regions WHERE id = NEW.culinary_region_id;
        IF region_place <> NEW.place_id THEN
            RAISE EXCEPTION 'the culinary region of an origin must belong to the same place';
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER trg_dish_origins_check BEFORE INSERT OR UPDATE ON dish_origins
    FOR EACH ROW EXECUTE FUNCTION dish_origins_check();

COMMIT;
