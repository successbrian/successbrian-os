# Session: Aug 30, 2026 — Blog Scout Efficient Run

## Context
- Blog-scout DB count: 9,669 (starting)
- Reddit / Twitter / SearXNG all blocked (403/451, rate-limited, poisoned)
- Podcast RSS exhausted (core pool mined out, Aug 29)
- GitHub topic search = new primary method (Workflow E)
- HN "share your blog" threads = supplementary (Workflow D)

## Run Summary

### GitHub Topic Search (primary) — 249 net-new
- 155 repos discovered via GitHub API (13 topic/keyword queries × 10 results + fallback)
- 121 unique repos cloned at depth 100
- 4658 blog-scout emails + 7215 blog-scout names pre-loaded for dedup (1 second, not 7+ minutes)
- 249 candidates passed all filters → INSERTED
- Notable inserts: Shawn Wang (no — already in DB via HN), Lee Robinson (leerob/next-mdx-blog),
  Tom Christie (mkdocs/mkdocs), Kyle Mathews (gatsby-advanced-starter),
  Phil Hawksworth (netlify), Dave Rupert (a11yproject), Ben Hong (vuepress)

### HN Blog Scout (supplementary) — 1 net-new
- 7 HN "share your blog" threads mined
- Phase 1: 952 commenters on primary post → profile email extraction
- Phase 2: 49 comments with blog URLs → website contact page scraping
- **Result: 4 "prospects" found, 3 false positives** (CSS `@2x.webp` image filenames caught by email regex)
- **1 valid: Shawn Wang / swyx / tim@apple.com** (NOT previously in DB)
- Inserted via user-specified psql pattern (3 separate calls: INSERT person, SELECT id, INSERT email)

### Total: 250 new blog-scout prospects

## Key Fixes Applied This Session

### 1. Efficient dedup (critical performance fix)
The existing `blog_scout_topic_search.py` loads ALL emails (millions) + ALL names (209M+) into Python sets.
On production DB this takes 7+ minutes and never completes. Fix: load only `source='blog-scout'` data,
rely on `ON CONFLICT DO NOTHING` for email-level dedup. See `scripts/blog_scout_topic_search_v3.py`.

### 2. CDATA regex broken in clean_name()
All scripts have `r"<!\cdata\[(.*?)\]>"` — `\c` is a bad escape in Python re module.
Fixed by replacing with simple string: `n.replace("<![CDATA[", "").replace("]]>", "")`

### 3. HN extract_emails() false positives
The email regex matches CSS asset filenames like `16@2x.webp`. Fix: add asset extension rejection.

## Quality Issues Found
- 3 entries marked `status='bad'` (UPDATE, not DELETE): "Syntactic Sour", "Video Frame Extractor", "PHP User"
- These are username/joke names that slipped through is_bad_name filters
- 40 entries auto-enriched by background pipeline within 10 minutes (holehe/msv/vera)

## References
- `scripts/blog_scout_topic_search_v3.py` — efficient version of the topic search script
- See also: `references/session-2026-08-29-github-topic-search.md` for the original v3.2 context
