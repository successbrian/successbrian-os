-- ============================================================================
-- Content Monolith Review Gate — Schema Additions
-- ============================================================================
-- Creates: content_monolith.reviews table
-- Creates: 2 triggers enforcing review gate
-- Run: sudo -u postgres psql -d ecosystem_central -f references/review-gate-schema.sql
-- ============================================================================

CREATE TABLE IF NOT EXISTS content_monolith.reviews (
    id SERIAL PRIMARY KEY,
    piece_id INT REFERENCES content_monolith.pieces(id) ON DELETE CASCADE,
    reviewer TEXT DEFAULT 'brian',
    comments TEXT,
    approved BOOLEAN DEFAULT false,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(piece_id)
);

CREATE INDEX IF NOT EXISTS idx_reviews_piece ON content_monolith.reviews(piece_id);
CREATE INDEX IF NOT EXISTS idx_reviews_status ON content_monolith.reviews(status);

CREATE OR REPLACE FUNCTION content_monolith.create_review_record()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status = 'review' AND OLD.status != 'review' THEN
        INSERT INTO content_monolith.reviews (piece_id, reviewer, status)
        VALUES (NEW.id, CURRENT_USER, 'pending')
        ON CONFLICT (piece_id) DO NOTHING;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_review_on_status_change ON content_monolith.pieces;
CREATE TRIGGER trg_review_on_status_change
    AFTER UPDATE OF status ON content_monolith.pieces
    FOR EACH ROW
    EXECUTE FUNCTION content_monolith.create_review_record();

CREATE OR REPLACE FUNCTION content_monolith.enforce_review_gate()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status IN ('scheduled', 'published') AND OLD.status NOT IN ('scheduled', 'published') THEN
        IF NOT EXISTS (
            SELECT 1 FROM content_monolith.reviews
            WHERE piece_id = NEW.id AND approved = true AND status = 'approved'
        ) THEN
            RAISE EXCEPTION 'REVIEW GATE: Piece #% must be reviewed and approved before status change to %. Run: content_mgr review %, then content_mgr approve %.', NEW.id, NEW.status, NEW.id, NEW.id;
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_review_gate ON content_monolith.pieces;
CREATE TRIGGER trg_review_gate
    BEFORE UPDATE OF status ON content_monolith.pieces
    FOR EACH ROW
    EXECUTE FUNCTION content_monolith.enforce_review_gate();