-- 001 up: sources. Every atlas fact (a region, a place, a culinary region, an origin) cites one of these.
-- Tiers follow the source citation policy: 1 = authoritative geography (UN M49, ISO 3166), 2 = identifiers and
-- official bodies (Wikidata, governments, UNESCO), 3 = enrichment (Wikipedia, books, academic food sources).
-- AI output, travel blogs, recipe sites and commercial rankings are not a source type: they cannot create geography.
BEGIN;

CREATE TABLE sources (
    id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source_type     varchar(50)  NOT NULL,
    tier            smallint     NOT NULL,
    source_name     varchar(255) NOT NULL,
    title           text,
    url             text,
    licence         varchar(255),
    publisher       varchar(255),
    source_language varchar(20),
    retrieved_at    timestamptz,
    created_at      timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT chk_sources_type CHECK (source_type IN (
        'un_m49', 'iso_3166', 'wikidata', 'government', 'unesco', 'wikipedia', 'book', 'academic', 'dataset')),
    CONSTRAINT chk_sources_tier CHECK (tier BETWEEN 1 AND 3),
    -- the tier is fixed by the type, so a Wikipedia page can never be filed as tier 1
    CONSTRAINT chk_sources_tier_matches_type CHECK (
        (source_type IN ('un_m49', 'iso_3166') AND tier = 1)
        OR (source_type IN ('wikidata', 'government', 'unesco') AND tier = 2)
        OR (source_type IN ('wikipedia', 'book', 'academic', 'dataset') AND tier = 3))
);

CREATE INDEX idx_sources_type ON sources (source_type);
CREATE INDEX idx_sources_name ON sources (source_name);

COMMIT;
