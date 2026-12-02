-- 002 up: regions, the UN M49 hierarchy (canonical world structure) plus EverFlavor's culinary groupings above
-- country level. Levels: 0 world, 1 M49 region (Africa, Americas, Asia, Europe, Oceania), 2 M49 sub-region,
-- 3 M49 intermediate region (Western Africa, Caribbean...), 4 an EverFlavor culinary area spanning countries
-- (Levant, Arabian Peninsula), 5 reserved. M49 rows carry their three-digit code; levels 0 to 3 must cite a tier-1
-- source (checked when the source is set, by trigger, since a CHECK cannot read another table).
BEGIN;

CREATE TABLE regions (
    id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    code             varchar(50)  NOT NULL UNIQUE,
    m49_code         char(3)      UNIQUE,
    name             varchar(255) NOT NULL,
    level            smallint     NOT NULL,
    parent_region_id uuid REFERENCES regions (id) ON DELETE RESTRICT,
    source_id        uuid NOT NULL REFERENCES sources (id) ON DELETE RESTRICT,
    source_reference text,
    created_at       timestamptz  NOT NULL DEFAULT now(),
    updated_at       timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT chk_regions_level CHECK (level BETWEEN 0 AND 5),
    CONSTRAINT chk_regions_root CHECK ((level = 0) = (parent_region_id IS NULL)),
    CONSTRAINT chk_regions_m49_code CHECK (m49_code IS NULL OR m49_code ~ '^[0-9]{3}$'),
    CONSTRAINT chk_regions_m49_levels CHECK (level > 3 OR m49_code IS NOT NULL)
);

CREATE INDEX idx_regions_parent ON regions (parent_region_id);
CREATE INDEX idx_regions_level ON regions (level);

-- a child sits below its parent; M49 levels cite tier 1
CREATE FUNCTION regions_check() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    parent_level smallint;
    source_tier  smallint;
BEGIN
    IF NEW.parent_region_id IS NOT NULL THEN
        SELECT level INTO parent_level FROM regions WHERE id = NEW.parent_region_id;
        IF parent_level >= NEW.level THEN
            RAISE EXCEPTION 'region % (level %) must sit below its parent (level %)', NEW.code, NEW.level, parent_level;
        END IF;
    END IF;
    SELECT tier INTO source_tier FROM sources WHERE id = NEW.source_id;
    IF NEW.level <= 3 AND source_tier <> 1 THEN
        RAISE EXCEPTION 'region % is M49 geography (level %) and must cite a tier-1 source', NEW.code, NEW.level;
    END IF;
    NEW.updated_at := now();
    RETURN NEW;
END $$;

CREATE TRIGGER trg_regions_check BEFORE INSERT OR UPDATE ON regions
    FOR EACH ROW EXECUTE FUNCTION regions_check();

COMMIT;
