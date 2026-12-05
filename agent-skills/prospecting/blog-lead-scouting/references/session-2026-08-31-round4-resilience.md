# Blog Scout — Round 4 (Aug 31, 2026): Fresh Terms + Resilience + Filter Hardening

## Yield result
38 net-new people+emails inserted (source='blog-scout', tags=['blogger']), 3
non-person rows cleaned to status='bad' post-insert ("Steve AI", "Mr. Dzen",
"Blocker PL"). Method: GitHub repo search sorted by `updated` on niche
personal-blog terms → shallow clone (depth 50) → `git log --format=%an|%ae` →
filter → full-DB dedup → insert.

## What restored yield (Round-4 fresh terms)
The core blog-platform repos (Ghost/WordPress/hugo/astro/next.js/etc.) are
saturated. Niche personal-blog topics surface SINGLE-AUTHOR repos whose owner IS
the blogger — highest signal per clone:

    "travel blog", "food blog", "lifestyle blog", "personal finance blog",
    "email newsletter", "newsletter", "substack", "content creator",
    "make money blogging", "blog income", "passive income blog",
    "side hustle blog", "start a blog", "how to start a blog", "guest post"

These are now appended to `scripts/blog_scout_personal_blogs.py` SEARCH_QUERIES.

## GitHub bio vs commit email — the real source
- GitHub **bios rarely contain raw emails** (0/125 logins in a bio sweep). The
  profile API returns `email=null` for privacy. Do not budget around bio emails.
- **Commit history is the reliable email source**, and `git clone` + `git log
  --format=%an|%ae` gets it WITHOUT consuming the unauthenticated API rate limit
  (60 req/hr core, 10/min search). The API commit fallback burns ~4-5 calls/user
  and 403s after ~15 profiles.

## Postgres connection-drop resilience pattern
The box runs a concurrent msv/enrichment swarm; Postgres periodically drops idle
connections ("server closed the connection unexpectedly" / "terminating connection
due to administrator command"). A long git-clone phase (10+ min) held an idle
connection that died before the insert loop. Fix:

1. Open the dedup connection, read the dedup sets, **close it** before the clone phase.
2. Persist the candidate list to a JSON file BEFORE insert (recovery if insert crashes).
3. Reconnect **per insert** (fresh connection each row) and retry on
   `psycopg2.OperationalError` up to 5x with a 2s backoff.
4. Do the authoritative dedup (`SELECT 1 FROM people.emails WHERE lower(email)=...)`)
   on the same fresh per-row connection, not a stale one.

## Filter hardening (applied to `blog_scout_topic_search_v3.py`)
- `BAD_EMAIL_SUBSTRINGS` += `.local`, `.home`, `@example.` (hostname/placeholder
  emails were slipping through: `erfan@erfans-macbook-air.local`, `johndoe@example.com`).
- `NON_PERSON_SUFFIXES` += `developer`, `publisher`, `agent`, `automator`,
  `expert`, `hobbyist` (role/handle names like "DevOps Automator", "SEO Hobby
  Expert" were passing as people).
- Residual manual-clean cases the filter can't catch cheaply: "Steve AI" (AI as a
  surname), "Mr. Dzen" (title as first name), "Blocker PL" (handle). Post-insert
  `UPDATE status='bad'` is the established cleanup.

## Round 4b (Aug 31 cron #2) — created_date gap + residual non-persons
- **52 inserted, 4 marked bad → 48 net-new.** Same `blog_scout_personal_blogs.py`
  pipeline (591 repos, ~30 min clone phase).
- **created_date was NULL on all inserts** — the script's INSERT omitted the column
  and `people.people.created_date` has NO DB default. This breaks time-based
  queries/dedup (the script's own name-dedup uses `created_date > ...`). FIXED:
  script INSERT now sets `created_date = now()`. Note ~3,700 older blog-scout rows
  still carry NULL created_date (pre-existing). `people.emails.created_at` has a
  default, so email-level dedup still works and prevents re-insertion.
- **Residual non-persons that slipped the filter** (cleaned to status='bad'):
  "Nusser Studios" (brand), "Mono Noob" (handle), "김현수 khstony" (GitHub login as
  surname), "Purposeful Living After 60" (blog title). "front-end developer|..." a
  pipe-corrupted author name bled into `primary_email` — repaired to the trailing
  email token manually. Consider rejecting `|` inside `%an` before `%an|%ae` split.

