-- Seed: the UN M49 world hierarchy (World, its 5 regions, their sub-regions and intermediate regions), with the
-- official three-digit codes, cited to the UN Statistics Division's standard. Run after migrations 001 to 006.
-- M49 has two intermediate levels people often flatten: Sub-Saharan Africa (202) holds Western, Middle, Eastern and
-- Southern Africa; Latin America and the Caribbean (419) holds the Caribbean, Central America and South America.
-- They are kept here as M49 has them; the World Explorer may skip a level that has a single choice.
-- Antarctica (010) is left out of navigation: no cuisine to show. Re-running is safe (ON CONFLICT DO NOTHING).
BEGIN;

INSERT INTO sources (id, source_type, tier, source_name, title, url, licence, publisher, source_language)
VALUES ('00000000-0000-4000-8000-000000000049', 'un_m49', 1, 'UN M49',
        'Standard country or area codes for statistical use (M49)', 'https://unstats.un.org/unsd/methodology/m49/',
        'UN terms of use', 'United Nations Statistics Division', 'en')
ON CONFLICT (id) DO NOTHING;

CREATE TEMP TABLE m49_seed (code text, m49 char(3), name text, level smallint, parent text) ON COMMIT DROP;
INSERT INTO m49_seed VALUES
    ('world', '001', 'World', 0, NULL),
    ('africa', '002', 'Africa', 1, 'world'),
    ('americas', '019', 'Americas', 1, 'world'),
    ('asia', '142', 'Asia', 1, 'world'),
    ('europe', '150', 'Europe', 1, 'world'),
    ('oceania', '009', 'Oceania', 1, 'world'),
    -- Africa
    ('northern_africa', '015', 'Northern Africa', 2, 'africa'),
    ('sub_saharan_africa', '202', 'Sub-Saharan Africa', 2, 'africa'),
    ('eastern_africa', '014', 'Eastern Africa', 3, 'sub_saharan_africa'),
    ('middle_africa', '017', 'Middle Africa', 3, 'sub_saharan_africa'),
    ('southern_africa', '018', 'Southern Africa', 3, 'sub_saharan_africa'),
    ('western_africa', '011', 'Western Africa', 3, 'sub_saharan_africa'),
    -- Americas
    ('northern_america', '021', 'Northern America', 2, 'americas'),
    ('latin_america_caribbean', '419', 'Latin America and the Caribbean', 2, 'americas'),
    ('caribbean', '029', 'Caribbean', 3, 'latin_america_caribbean'),
    ('central_america', '013', 'Central America', 3, 'latin_america_caribbean'),
    ('south_america', '005', 'South America', 3, 'latin_america_caribbean'),
    -- Asia
    ('central_asia', '143', 'Central Asia', 2, 'asia'),
    ('eastern_asia', '030', 'Eastern Asia', 2, 'asia'),
    ('south_eastern_asia', '035', 'South-eastern Asia', 2, 'asia'),
    ('southern_asia', '034', 'Southern Asia', 2, 'asia'),
    ('western_asia', '145', 'Western Asia', 2, 'asia'),
    -- Europe
    ('eastern_europe', '151', 'Eastern Europe', 2, 'europe'),
    ('northern_europe', '154', 'Northern Europe', 2, 'europe'),
    ('southern_europe', '039', 'Southern Europe', 2, 'europe'),
    ('western_europe', '155', 'Western Europe', 2, 'europe'),
    -- Oceania
    ('australia_new_zealand', '053', 'Australia and New Zealand', 2, 'oceania'),
    ('melanesia', '054', 'Melanesia', 2, 'oceania'),
    ('micronesia', '057', 'Micronesia', 2, 'oceania'),
    ('polynesia', '061', 'Polynesia', 2, 'oceania');

-- one level at a time, so every parent exists before its children
DO $$
DECLARE
    lvl smallint;
BEGIN
    FOR lvl IN 0..3 LOOP
        INSERT INTO regions (code, m49_code, name, level, parent_region_id, source_id, source_reference)
        SELECT s.code, s.m49, s.name, s.level, p.id, '00000000-0000-4000-8000-000000000049', 'M49 code ' || s.m49
        FROM m49_seed s LEFT JOIN regions p ON p.code = s.parent
        WHERE s.level = lvl
        ON CONFLICT (code) DO NOTHING;
    END LOOP;
END $$;

COMMIT;
