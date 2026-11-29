-- 2026-11-02 content ideas store (Brian's build order, 2026-11-02:
-- "build code that pulls this and writes it to postgresql, anythingllm"
-- + his storage rule same day: "write these somewhere, don't bury our
-- clerk"). Content ideas from collectors land HERE — a dedicated store —
-- never item-by-item into atlas.scattered_captures (the clerk's queue).
-- State lives in PostgreSQL per R32; the readable digest edition is
-- embedded into AnythingLLM by tools/collectors/content_ideas.py.
CREATE TABLE IF NOT EXISTS successbrian_os.content_ideas (
    id           bigserial PRIMARY KEY,
    source       text NOT NULL,            -- reddit
    community    text NOT NULL,            -- LocalLLaMA | homelab
    feed         text NOT NULL,            -- hot | new (feed that surfaced it)
    external_id  text NOT NULL,            -- Atom entry id (t3_...)
    title        text NOT NULL,
    body         text,                     -- post text, tags stripped, truncated
    author       text,
    url          text,
    published_at timestamptz,
    first_seen   timestamptz NOT NULL DEFAULT now(),
    last_seen    timestamptz NOT NULL DEFAULT now(),
    seen_count   integer NOT NULL DEFAULT 1,
    status       text NOT NULL DEFAULT 'new',  -- new | used | dismissed
    raw          jsonb,
    UNIQUE (source, external_id)
);
CREATE INDEX IF NOT EXISTS content_ideas_community_idx
    ON successbrian_os.content_ideas (community, published_at DESC);
CREATE INDEX IF NOT EXISTS content_ideas_status_idx
    ON successbrian_os.content_ideas (status, first_seen DESC);
COMMENT ON TABLE successbrian_os.content_ideas IS
 'Dedicated content-ideas store (2026-11-02). Written by tools/collectors/content_ideas.py only. Content ideas, NOT leads (Brian, 2026-11-02). Never filed to the clerk''s capture queue item-by-item; the clerk sees digests at most.';
