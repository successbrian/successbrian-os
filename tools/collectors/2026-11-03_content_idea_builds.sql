-- 2026-11-03 stage 2: builds selection + deep reads (Brian, 2026-11-03:
-- capture the builds that are "truly good and relatable"). Verdicts are
-- word-rule labels with reasons in words (the clerk pattern — no numeric
-- scores). Deep reads store the comment threads of selected builds,
-- because that is where the parts lists and advice live; the route is
-- the per-post .rss feed, which dies with all Reddit RSS on 2026-11-13.
ALTER TABLE successbrian_os.content_ideas
    ADD COLUMN IF NOT EXISTS is_build boolean NOT NULL DEFAULT false,
    ADD COLUMN IF NOT EXISTS build_verdict text,
    ADD COLUMN IF NOT EXISTS build_reason text,
    ADD COLUMN IF NOT EXISTS deep_read_at timestamptz;
CREATE INDEX IF NOT EXISTS content_ideas_build_idx
    ON successbrian_os.content_ideas (build_verdict, deep_read_at);
CREATE TABLE IF NOT EXISTS successbrian_os.content_idea_comments (
    id           bigserial PRIMARY KEY,
    idea_id      bigint NOT NULL REFERENCES successbrian_os.content_ideas(id),
    external_id  text NOT NULL,            -- Atom entry id (t1_...)
    author       text,
    body         text,
    published_at timestamptz,
    fetched_at   timestamptz NOT NULL DEFAULT now(),
    UNIQUE (idea_id, external_id)
);
COMMENT ON TABLE successbrian_os.content_idea_comments IS
 'Deep-read comment threads for selected (good + relatable) build ideas, 2026-11-03. Written by tools/collectors/content_ideas.py builds stage only.';
