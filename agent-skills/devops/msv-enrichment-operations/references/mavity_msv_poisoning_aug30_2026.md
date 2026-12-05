# mavity_msv Poisoning — Aug 30, 2026 Investigation

## Summary

The `mavity_msv` scraper (PID 2301504 on VPS `100.118.196.66`, path `/root/mavity_msv_scraper.py`) was inserting junk emails into `people.emails` — role addresses like `info@*` assigned to thousands of unrelated people, and raw list-literal strings as email values. A junk-email gate was deployed Aug 20, 2026. **New poisoning has stopped.** The historical damage remains.

## Historical Damage (pre-gate)

| Metric | Count | Date Range |
|--------|-------|------------|
| `info@menstoppingviolence.org` assigned to unique people | 17,467 | Aug 2-20, 2026 |
| People with >10 mavity_msv emails | 11,383 | Historical |
| Total mavity_msv emails in `people.emails` | 312,148 | Historical |
| Last 24h mavity_msv emails (post-gate) | 6,040 | Aug 29-30 |

## The Bugs (pre-gate)

1. **Role address not blocked**: `info@menstoppingviolence.org` matched the `ROLE_LOCAL_PARTS` gate on the *scraper* side (Aug 20), but entries were already in the DB from before the gate existed. The role gate was deployed AFTER these were inserted.
2. **List-literal strings as email values**: A defensive `ast.literal_eval()` block existed in the scraper, but emails from the MSV API came as raw Python list repr strings — the literal eval caught most but edge cases slipped through as `"['countryqt03@cs.com', 'kendall.brown@mindspring.com', ...]"`.

## Junk-Email Gate Deployment (Aug 20, 2026)

The gate was added to `mavity_msv_scraper.py` on the VPS. It blocks:
- Role local parts: `info`, `support`, `admin`, `contact`, `sales`, `hello`, `team`, `noreply`, `no-reply`, `donotreply`, etc.
- Placeholder local parts: `me`, `name`, `yourname`, `firstname`, `lastname`, `email`, `test`, `foo`, `bar`, `john`, `jane`, `doe`, etc.
- Reserved domains: `example.com`, `test.com`, `localhost`, etc.
- Sentry/ingest tokens: domain contains `sentry` or `ingest`, hex-token local parts 32+ chars
- HTML entity leakage: `u003e`, `&gt;`, `&amp;` prefixed to local parts

**Gate confirmed working** (Aug 30): last 24h emails are clean, no list-literals, no role addresses.

## Current State (Aug 30, 2026)

- Scraper running: PID 2301504 on VPS, `/root/mavity_msv_scraper.py`
- DB: `people_unified` on `100.118.53.47`, gamma_fleet user
- `people.emails` table, `source = 'mavity_msv'`
- 6,040 emails/24h — all clean
- No outreach system uses `oliabo_leads` with mavity_msv emails (113 oliabo_leads total, checked join — none poisoned)

## Cleanup Applied (Aug 30, 2026)

Surgical cleanup: **32,498 rows deleted** — role inboxes (17,504) and list-literals (14,994). Remaining: 279,707. Entries with 23-32 person_ids for same email are legitimate (same family shared computer). NOT poisoning.

**Duplicate people are a SEPARATE problem**: One person (Brittney Brown, Chicago, IL) appears as 32 `people.people` records. The mavity_msv scraper does NOT create people — it receives `person_id` from the task queue. The duplicates pre-exist in `people.tasks` as 1.23M stale `msv_lookup` tasks with NULL `source_group` (created June 12 – July 9 by old scrapers). Current scraper is clean. See Section 10 in the parent SKILL.md for full root-cause analysis and fix options.

## Query Snippets

```sql
-- Check role address pollution
SELECT email, COUNT(DISTINCT person_id) as victims
FROM people.emails WHERE source = 'mavity_msv'
GROUP BY email ORDER BY victims DESC LIMIT 5;

-- People with suspicious email counts
SELECT person_id, COUNT(*) as email_count
FROM people.emails WHERE source = 'mavity_msv'
GROUP BY person_id HAVING COUNT(*) > 10
ORDER BY email_count DESC LIMIT 10;

-- List-literal strings in email field
SELECT email FROM people.emails
WHERE source = 'mavity_msv' AND email LIKE '[%' LIMIT 5;

-- Last 24h emails (verify gate working)
SELECT LEFT(email, 50), COUNT(*)
FROM people.emails
WHERE source = 'mavity_msv' AND created_at > NOW() - INTERVAL '24 hours'
GROUP BY 1 ORDER BY 2 DESC LIMIT 10;
```

## Related Files

- Scraper: `/root/mavity_msv_scraper.py` on VPS `100.118.196.66`
- Junk gate: `junk_email_gate.py` at `/home/successbrian/.hermes/profiles/vera/skills/prospecting/enrichment-pipeline/scripts/junk_email_gate.py`
- Vera repair script: `/home/successbrian/.hermes/profiles/vera/skills/prospecting/enrichment-pipeline/scripts/vera_repair_list_literal.py`
