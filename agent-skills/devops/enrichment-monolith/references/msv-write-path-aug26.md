# MSV Write-Path Silent Drop — Aug 26, 2026

## The Incident

The verified MSV scraper (`verified-msv-scraper@1-8`) ran for ~6 days (Aug 19-25)
silently discarding EVERYTHING it scraped, while monitoring reported "healthy
15K/day". Two independent failures compounded:

1. **A key-name mismatch** meant profiles were scraped but never written.
2. **Monitoring counted task completions, not data written**, so the drop was invisible.

## Root Cause #1: Key-name mismatch (the killer)

`fetch_msv_profiles()` built each profile dict with these keys:

```python
scraped_profs.append({
    'name': prof_name,        # lowercased!
    'phones': phones,
    'emails': ems,
    'addresses': prof_addresses,
    'relatives': rels,        # raw dicts, not name strings
})
```

But `process_single_record()` read DIFFERENT keys:

```python
profile_url = prof.get('@id', '')        # NEVER present -> always ''
prof_name   = prof.get('name', '')
phones      = prof.get('telephone', [])   # stored as 'phones', not 'telephone'
emails      = prof.get('email', [])       # stored as 'emails', not 'email'
related     = prof.get('relatedTo', [])   # stored as 'relatives', not 'relatedTo'
```

The `@id` was the fatal one. The guard:

```python
if not profile_url or not prof_name:
    continue
```

`profile_url` was ALWAYS empty (no `@id` key ever stored), so EVERY profile was
skipped at the guard. The log line "✅ Done — 0 new persons created, 25 total
profiles" looked like a successful re-scrape, not a total failure.

**Why it took 6 days to notice:** "0 new persons created" is a legitimately
plausible outcome when re-scraping already-known names. Nothing distinguished
"wrote 0 because already exists" from "wrote 0 because data was dropped".

## Root Cause #2: Monitoring measured the wrong thing

`msv_spotcheck.py` counted `people.tasks` rows with `status IN ('done','completed')`.
The scraper marks tasks done in the `not_found`/`no_data` branches AND in the
(failed) `found` branch, so task completions kept flowing at 15K/day while the
`found`-branch writes were silently skipped.

The "healthy" signal was a **false green**: throughput of task transitions, not
throughput of data INSERTs.

## The Masked-Bug Cascade

Fixing `@id` did NOT immediately fix the pipeline — it exposed 3 more bugs that
the `@id` guard had been hiding, one at a time:

| Bug | Symptom after prior fix |
|-----|------------------------|
| `_find_or_create_profile()` called without `conn` (4th arg missing) | `TypeError: missing 1 required positional argument: 'source_person_id'` |
| `_write_person_phones()` called without `conn` | `TypeError: missing 1 required positional argument: 'phones'` |
| `_write_person_emails()` / `_write_related_to()` called without `conn` | same class |
| `_find_or_create_profile()` SELECT-then-INSERT race on `verified_profile_map` | concurrent scrapers throw unique-violation on `profile_url` |

**Lesson:** when a guard `continue`s on missing data, every line of code AFTER
the guard is dead in production and has never been exercised. Fixing the guard
is the START of the debugging, not the end.

## The Fixes Applied

1. `fetch_msv_profiles` now stores `@id`, proper-case `name`, `telephone`,
   `email`, `relatives` (name strings) — matching what the writer reads.
2. All four write calls now pass `conn`.
3. `_find_or_create_profile` is idempotent: `ON CONFLICT (profile_url) DO NOTHING`
   + re-select the winner on a lost race.
4. `_write_related_to` wraps person-create and connection-insert in try/except so
   one failure doesn't roll back the connection write.

## The Invariant That Would Have Caught It (added to the scraper)

```python
skipped_guard = 0
for prof in profiles:
    if not profile_url or not prof_name:
        skipped_guard += 1
        continue
    ...
if len(profiles) > 0 and skipped_guard == len(profiles):
    log(f"🚨 INVARIANT VIOLATION: found {len(profiles)} profiles but ALL "
        f"rejected by @id/name guard — data being silently dropped")
```

This screams the moment 100% of profiles are rejected at the guard — the exact
signature of the Aug 19-25 failure.

## Writes-Based Spot-Check (rewrite of msv_spotcheck.py)

The spot-check now counts actual INSERTs, not task completions:

| Metric | Table | Filter |
|--------|-------|--------|
| new_people | `people.verified_profile_map` | (308K rows; proxy for person growth) |
| emails | `people.emails` | `source = 'msv'` |
| relatives | `people.personal_connections` | `source = 'msv_verified'` |

**Alert logic:** if `emails` AND `relatives` are both zero for 3h → CRITICAL.
`new_people` stays zero during legitimate re-scrape, so it's NOT part of the
dead-pipeline test (discovery signal, not throughput signal).

**Critical-only paging:** only CRITICAL pushes to Brian's Telegram (via
`successbrian:outbox` Redis list). Degraded/zero-new-people is expected during
re-scrape and must NOT page.

## Full-Scan Traps (query-cost lessons)

- `people.people` = 205M rows, `people.phones` = 20M rows.
- `COUNT(*) WHERE <ts_col> >= now()-interval` with no composite index = full seq
  scan that PostgreSQL KILLS (backend terminated / "server closed connection").
- Use `people.verified_profile_map` (308K) as new-person proxy — the scraper
  inserts a map row + person row in the same transaction.
- Add partial indexes before timestamp counts:
  `CREATE INDEX CONCURRENTLY ... ON t (created_at) WHERE source = 'msv'`.

## Services Must Be Enabled

`verified-msv-scraper@{1..8}` were `disabled` in systemd — a reboot would have
silently killed the 15K/day pipeline with no restart. Fixed with
`sudo systemctl enable verified-msv-scraper@{1..8}`.

## Alert Delivery Path (verified working)

The spot-check pushes CRITICAL to Brian via:

```
Redis list successbrian:outbox (host 127.0.0.1:6379, password RedisA2A2026SecurePass)
  -> successbrian-svc (pops list, sends Telegram)
  -> Brian's Telegram
```

Outbox JSON shape:
```json
{"from": "altair", "text": "[MSV] CRITICAL: ...", "priority": 1, "urls": []}
```
priority 1 = red/critical icon, 2 = yellow/warning.

## Connection Pool Gotcha

The `successbrian` role hit `remaining connection slots reserved for SUPERUSER`
because 12 connections were `idle in transaction` (scrapers holding cursors open
between cycles). `max_connections=100`. When count queries start failing with
"connection slots reserved", check `pg_stat_activity` for idle-in-transaction
leaks before blaming the query.
