-- 010 up: each recipe's scores and level, as scripts/knowledge/recipe_debt.py computes them.
-- Completeness (0-100): ingredients 20, measurements 20, instructions 20, servings 10, prep time 10, cook time 10,
-- source link 10; a total time the source gives counts for prep and cook (review item 44). Grade from it:
-- 90-100 Complete, 70-89 Strong, 50-69 Partial, 30-49 Weak, 0-29 Stub.
-- Level (0-6): 1 ingredients, 2 + instructions, 3 + servings, 4 + prep and cook time, 5 + measurements,
-- 6 fully sourced, provenance verified and review completed. Only 5 and 6 are complete recipes.
-- Level 6 needs the person's review that approved it, and no open conflict on the recipe.
BEGIN;

CREATE TABLE recipe_scores (
    recipe_id          uuid PRIMARY KEY REFERENCES recipes (id) ON DELETE RESTRICT,
    completeness_score smallint    NOT NULL,
    provenance_score   smallint,
    accuracy_score     smallint,
    overall_score      smallint,
    level              smallint    NOT NULL,
    grade              varchar(10) GENERATED ALWAYS AS (
        CASE WHEN completeness_score >= 90 THEN 'Complete'
             WHEN completeness_score >= 70 THEN 'Strong'
             WHEN completeness_score >= 50 THEN 'Partial'
             WHEN completeness_score >= 30 THEN 'Weak'
             ELSE 'Stub' END) STORED,
    review_id          uuid REFERENCES reviews (id) ON DELETE RESTRICT,
    scored_by          varchar(255) NOT NULL DEFAULT 'scripts/knowledge/recipe_debt.py',
    updated_at         timestamptz  NOT NULL DEFAULT now(),
    CONSTRAINT chk_recipe_scores_range CHECK (
        completeness_score BETWEEN 0 AND 100
        AND (provenance_score IS NULL OR provenance_score BETWEEN 0 AND 100)
        AND (accuracy_score IS NULL OR accuracy_score BETWEEN 0 AND 100)
        AND (overall_score IS NULL OR overall_score BETWEEN 0 AND 100)),
    CONSTRAINT chk_recipe_scores_level CHECK (level BETWEEN 0 AND 6),
    -- level 5 has every part but possibly the source link (10 points), so it scores at least 90
    CONSTRAINT chk_recipe_scores_complete CHECK (level < 5 OR completeness_score >= 90),
    CONSTRAINT chk_recipe_scores_reviewed CHECK (level < 6 OR review_id IS NOT NULL)
);

CREATE INDEX idx_recipe_scores_level ON recipe_scores (level);

CREATE FUNCTION recipe_scores_check() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.level = 6 THEN
        IF (SELECT status FROM reviews WHERE id = NEW.review_id) IS DISTINCT FROM 'approved' THEN
            RAISE EXCEPTION 'level 6 needs an approved review';
        END IF;
        IF EXISTS (SELECT 1 FROM recipe_conflicts WHERE recipe_id = NEW.recipe_id AND status = 'open') THEN
            RAISE EXCEPTION 'level 6 needs every conflict on the recipe closed';
        END IF;
    END IF;
    NEW.updated_at := now();
    RETURN NEW;
END $$;

CREATE TRIGGER trg_recipe_scores_check BEFORE INSERT OR UPDATE ON recipe_scores
    FOR EACH ROW EXECUTE FUNCTION recipe_scores_check();

COMMIT;
