# Blog Scout — Round 5 (Sep 1, 2026): Fresh Micro-Niche Terms + Curated List Discovery

## Yield Result
**61 net-new** people+emails inserted (source='blog-scout', tags=['blogger']). Method: GitHub repo search sorted by `updated` on niche personal-blog terms → shallow clone (depth 50) → `git log --format=%an|%ae` → filter → full-DB dedup → insert.

## What Restored Yield (Round 5 Fresh Terms)
Core blog-platform repos saturated; niche personal-blog topics surface SINGLE-AUTHOR repos whose owner IS the blogger. Fresh rotation terms added to `blog_scout_personal_blogs.py` SEARCH_QUERIES:

    "mom blog", "mommy blog", "food blogger", "recipe blog",
    "fitness blog", "tech blog", "coding blog", "dev blog",
    "photography blog", "fashion blog", "book blog", "parenting blog",
    "diy blog", "home decor blog", "review blog", "niche site",
    "affiliate blog", "travel blogger", "lifestyle blogger"

## Curated List Discovery: awesome-personal-blogs (jkup/awesome-personal-blogs)
**High-value supplementary source** — 200+ personal tech blog URLs in a single markdown file.
- Each entry = a personal blog URL → clone the repo (if on GitHub Pages / GitHub repo) → extract owner email from commit history
- High signal: these are ACTIVE personal bloggers, not platform contributors
- Access via raw GitHub: `https://raw.githubusercontent.com/jkup/awesome-personal-blogs/master/readme.md`
- Next step: build a script to parse this list, identify GitHub-hosted blogs, clone, extract emails

## Podcast RSS Pipeline (Workflow A) — CONFIRMED SATURATED
- 57 search terms (core + niche rotations from Aug 29)
- 507 unique feeds → 363 with `<itunes:owner>` → 117 passed strict `is_person_name` + `is_generic_email` filters
- **Only 1 net-new** (Larry Swanson). 116 skipped as email/name duplicates
- **Do not run as primary**. Use only as supplementary with completely fresh niche terms, or pivot to new source (GitHub personal-blog repos, curated lists, licensing boards).

## Key Operational Learnings

### 1. GitHub Search Rate Limit Handling
Unauthenticated search API: **10 req/min, 60 req/hr**. On 403, wait **65 seconds** (full window reset). The script `blog_scout_personal_blogs.py` implements this with a 3-retry loop. Do not budget around bio emails — GitHub profile API returns `email=null` for privacy. **Commit history via `git clone` + `git log --format=%an|%ae` is the reliable email source** and does not consume search API quota (only the initial repo search does).

### 2. Filter Hardening (applied to `blog_scout_topic_search_v3.py`)
- `BAD_EMAIL_SUBSTRINGS` += `.local`, `.home`, `@example.` (hostname/placeholder emails: `erfan@erfans-macbook-air.local`, `johndoe@example.com`)
- `NON_PERSON_SUFFIXES` += `developer`, `publisher`, `agent`, `automator`, `expert`, `hobbyist` (role/handle names: "DevOps Automator", "SEO Hobby Expert", "Cursor Agent")
- Residual manual-clean cases: "Steve AI", "Mr. Dzen", "Blocker PL", "Nusser Studios", "Mono Noob", "김현수 khstony", "Purposeful Living After 60" → post-insert `UPDATE status='bad'`
- Consider rejecting `|` inside `%an` before `%an|%ae` split (pipe-corrupted author names bleed into email field)

### 3. Postgres Connection-Drop Resilience Pattern
The box runs concurrent MSV/enrichment swarms; Postgres periodically drops idle connections ("server closed the connection unexpectedly"). Long git-clone phase (10+ min) holds idle connection that dies before insert loop. Fix implemented in `blog_scout_personal_blogs.py`:
1. Open dedup connection, read sets, **close it** before clone phase
2. Persist candidate list to JSON file BEFORE insert (recovery if insert crashes)
3. Reconnect **per insert** (fresh connection each row) and retry on `psycopg2.OperationalError` up to 5x with 2s backoff
4. Authoritative dedup (`SELECT 1 FROM people.emails WHERE lower(email)=...`) on same fresh per-row connection, not stale one

### 4. created_date Must Be Explicitly Set
`people.people.created_date` has **NO DB default**. Script INSERT must include `created_date = now()` or rows get NULL and drop out of time-based queries/dedup. `people.emails.created_at` HAS a default, so email-level dedup still works and prevents re-insertion. ~3,700 older blog-scout rows still carry NULL created_date (pre-existing).