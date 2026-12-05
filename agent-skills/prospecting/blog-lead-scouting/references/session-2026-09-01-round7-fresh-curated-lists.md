# Session 2026-09-01 — Round 7 Fresh Curated Blog Lists

## What happened
- Cron task: find 5–10 blog prospects (starting/growing/monetizing blogs), insert into `people_unified`.
- Reddit: bot-detection block (standing constraint).
- Twitter/X: blocked from this environment (standing constraint).
- SearXNG: poisoned for this query class.
- GitHub API search: rate-limited (avoided — used direct clone instead).

## Approach
Direct `git clone` of fresh curated blog-list repos NOT previously harvested, then
`git log --format=%an|%ae` extraction, v3 filter functions, DB-level dedup.

## Repo results
| Repo | Depth | Authors | Notes |
|------|-------|---------|-------|
| kilimchoi/engineering-blogs | 150 | 87 | canonical engineering/personal blog list — HIGH YIELD |
| rShetty/awesome-podcasts | 100 | 130 | podcast/blogger adjacent — HIGH YIELD |
| learn-anything/blogs | 100 | 15 | curated blog list |
| mzlogin/awesome-adb | 50 | 10 | OFF-TOPIC (ADB tooling) — skip in future |
| abeldonate/awesome-blogs | — | clone FAILED | do not retry |
| mattnotmax/awesome-personal-blogs | — | clone FAILED | do not retry |
| endymion1818/awesome-personal-blogs | — | clone FAILED | do not retry |
| fukuball/Awesome-Blog | — | clone FAILED | do not retry |

## DB result
- 12 net-new prospects inserted (IDs 283995952 – 283995963).
- Source: `blog-scout`, tags: `['blogger']`, status: `new`.
- All have verified emails; `created_date=now()`; `primary_email` backfilled.
- 0 NULL primary_email; 0 bad (noreply/github-placeholder/example.com/bot) rows.

## Dedup notes
- Email dedup against ALL sources via `WHERE lower(email) = ANY(%s)` (uses idx_emails_lower_email).
- Name dedup against full blog-scout history (11,131 names loaded).
- 10 cross-source email dupes caught and skipped.
- Some inserted emails are company domains (@docker.com, @mesosphere.com, @upgrad.com,
  @babbel.com) — these are real people who contributed their own engineering blog to
  kilimchoi/engineering-blogs (valid blogger ICP), not random corporate committers.

## Next run (rotation)
`kilimchoi/engineering-blogs` and `rShetty/awesome-podcasts` are now partially harvested.
Future rotation: re-sweep both at deeper depth (200–500) for the long tail, or find new
curated lists. Do NOT retry the four FAILED repos.
