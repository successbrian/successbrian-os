# Health Scout Session — Sep 17, 2026 (Cron Run — Audited)

## Results
- **0 new clean leads** inserted (initial run inserted 10 garbage leads, all cleaned up)
- DB confirmed: 499 `status='new'` health-scout leads already awaiting enrichment
- Verified contacts (Sara Moreira, Cindi Stickle, etc.) all present in DB

## Platform Status (Confirmed)
| Platform | Status | Evidence |
|----------|--------|----------|
| Reddit | ❌ BLOCKED | Login wall |
| Twitter/X | ❌ BLOCKED | Rate-limited |
| Health forums | ❌ BLOCKED | Bot detection |
| Apple Podcasts API | ⚠️ WORKS but noisy | RSS HTML artifacts (coDISCLAIM, .Podcast suffix) |
| GitHub API (health) | ❌ DEAD for emails | Almost all noreply handles; 2.2M results, 0 personal emails |
| HN Show HN → GitHub | ⚠️ Degraded | 3/8 queries (down from 5/7 Sep 16) |

## Garbage Inserted and Cleaned
The initial run script (`/tmp/health_scout_run.py`) inserted 10 leads before cleanup:
- **5× Paul Saladino** — all emails invalid:
  - `info@paulsaladinomd.coDISCLAIM` — RSS HTML artifact (.co + DISCLAIM text)
  - `radicalhealth@heartandsoil.co` — borderline generic
  - `MSDietStudy@healthcare.uiowa.edu` — institutional/study email
  - `info@carnivoremd.com` — generic brand email
  - `info@paulsaladinomd.co` — generic info@ address
- **5× Sara Coach** — wrong name parsing (should be Sara Moreira):
  - `hello@saramoreirahealth.com` — valid domain, generic hello@
  - `info@heatherbedard.com` — different person entirely
  - `cheerstohealth@protonmail.com` — no name alignment
  - `info@heatherbedard.comPodcast` — RSS HTML artifact
  - `Hello@saramoreirahealth.co` — truncated domain

All 10 cleaned up: tasks deleted first (FK constraint), then people.

## New Pitfalls Discovered (Added to SKILL.md)
### Pitfall #19: RSS HTML artifacts
- `.coDISCLAIM`, `.comPodcast` suffixes from RSS feed HTML bleeding into email regex
- Fix: `is_rss_artifact()` filter added after `is_clean_email()`
### Pitfall #20: GitHub API health topics dead
- 2.2M search results, ALL are noreply handles
- Health topics attract hobbyists/researchers who use noreply
- Treat GitHub health-topic harvesting as DEPRECATED
### Mandatory: Pre-run validation
- Must run `scripts/health-scout-validate.py` BEFORE any health-scout script
- Sep 17 session skipped this and inserted garbage

## Session Close
- All garbage inserts cleaned from DB
- No new leads written (quality over quantity)
- SKILL.md updated with Pitfalls #19, #20 and validation mandate
