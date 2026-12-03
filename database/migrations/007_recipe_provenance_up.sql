-- 007 up: recipes and the sources each recipe comes from (the foundation-first brief, med27-coder, 2026-12-03).
-- recipes: one recipe of a dish; its values (ingredients, amounts, times...) live in recipe_field_sources (008),
--   each with the source it came from, so no value exists without provenance.
-- recipe_sources: one source of one recipe, on the recipe tier scale (1 to 5). This scale is for recipe knowledge
--   and is separate from the geography tiers of `sources` (001), which stay as they are:
--   1 canonical (government, UNESCO, academic, culinary institution, official recipe source)
--   2 structured knowledge (Wikidata, Wikimedia structured data, a national database)
--   3 editorial (Wikipedia, a food encyclopedia, a culinary reference site)
--   4 community (a community recipe collection such as the Wikibooks Cookbook, a recipe site, a recipe dataset)
--   5 unsupported (AI output, an unsourced claim, social media, an anonymous submission): review only, never
--     accepted as recipe data (008 enforces it).
-- The tier is fixed by the source type, so a recipe site can never be filed as tier 1.
BEGIN;

CREATE TABLE recipes (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    dish_id     uuid REFERENCES dishes (id) ON DELETE RESTRICT,   -- the atlas dish it makes, when it is matched
    name        varchar(255) NOT NULL,
    created_at  timestamptz  NOT NULL DEFAULT now(),
    updated_at  timestamptz  NOT NULL DEFAULT now()
);

CREATE INDEX idx_recipes_dish ON recipes (dish_id);

CREATE TABLE recipe_sources (
    id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    recipe_id        uuid         NOT NULL REFERENCES recipes (id) ON DELETE RESTRICT,
    source_type      varchar(50)  NOT NULL,
    source_tier      smallint     NOT NULL,
    source_name      text         NOT NULL,
    source_url       text,
    citation         text,                       -- the citation reference: page title, revision, dataset row
    publisher        text,
    licence          varchar(255),
    language_code    varchar(20),
    retrieved_at     timestamptz  NOT NULL,
    confidence_score numeric(5, 2),
    review_status    varchar(30)  NOT NULL DEFAULT 'unreviewed',
    created_at       timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT chk_recipe_sources_type CHECK (source_type IN (
        'government', 'unesco', 'academic', 'culinary_institution', 'official_recipe',
        'wikidata', 'structured_data', 'national_database',
        'wikipedia', 'encyclopedia', 'reference_site',
        'community_recipes', 'recipe_site', 'recipe_dataset',
        'ai_output', 'unsourced', 'social_media', 'anonymous')),
    CONSTRAINT chk_recipe_sources_tier CHECK (source_tier BETWEEN 1 AND 5),
    CONSTRAINT chk_recipe_sources_tier_matches_type CHECK (
        (source_type IN ('government', 'unesco', 'academic', 'culinary_institution', 'official_recipe')
            AND source_tier = 1)
        OR (source_type IN ('wikidata', 'structured_data', 'national_database') AND source_tier = 2)
        OR (source_type IN ('wikipedia', 'encyclopedia', 'reference_site') AND source_tier = 3)
        OR (source_type IN ('community_recipes', 'recipe_site', 'recipe_dataset') AND source_tier = 4)
        OR (source_type IN ('ai_output', 'unsourced', 'social_media', 'anonymous') AND source_tier = 5)),
    CONSTRAINT chk_recipe_sources_confidence CHECK (confidence_score IS NULL OR confidence_score BETWEEN 0 AND 100),
    CONSTRAINT chk_recipe_sources_status CHECK (review_status IN ('unreviewed', 'verified', 'rejected')),
    CONSTRAINT chk_recipe_sources_url CHECK (source_url IS NULL OR source_url ~ '^https?://'),
    -- 008 and 009 point at (id, recipe_id), so a value or a conflict can only cite a source of its own recipe
    CONSTRAINT uq_recipe_sources_recipe UNIQUE (id, recipe_id)
);

CREATE INDEX idx_recipe_sources_recipe ON recipe_sources (recipe_id);
CREATE INDEX idx_recipe_sources_tier ON recipe_sources (source_tier);

COMMIT;
