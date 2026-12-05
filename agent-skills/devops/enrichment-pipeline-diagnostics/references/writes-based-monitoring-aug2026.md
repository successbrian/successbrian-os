# Writes-Based Monitoring — track data ADDED, not task completions (Aug 26, 2026)

## The failure this prevents

`msv_spotcheck.py` (v1) measured `people.tasks` rows marked `done`/`completed` and
reported **"healthy 15K/day"** every 15 min. In reality, the verified MSV scraper's
write path was broken (a key-mismatch guard skipped every profile) and the pipeline
silently **discarded results for 6+ days (Aug 19-25)** while the monitor stayed green.

Root cause of the false green: **task completions ≠ data written.** A task can be
marked `done` while its payload is thrown away (guard skips the write loop, dedupe
discards a re-scrape, exception is swallowed). Monitoring task state transitions is
measuring the *queue*, not the *output*.

**Brian's directive (verbatim):** "I need results tracked. data added tracked. not
bull shit tracked." This is the standing monitoring philosophy for the enrichment
pipeline: measure actual INSERTs into data tables, never task/queue transitions.

## The writes-based metric design

Each metric = `COUNT(*)` on a real data table, filtered by source tag AND a timestamp,
over (a) last hour, (b) since midnight, (c) a zero-write alert window (3h).

| Metric | Table | Filter | Timestamp col |
|--------|-------|--------|---------------|
| new_people | `people.verified_profile_map` | `1=1` | `created_at` |
| emails | `people.emails` | `source = 'msv'` | `created_at` |
| relatives | `people.personal_connections` | `source = 'msv_verified'` | `created_at` |

- `new_people` derives from `verified_profile_map` because `_find_or_create_profile`
  inserts a `people.people` row AND a map row in the same transaction — map growth ==
  new-person growth. It is a DISCOVERY signal, not throughput.
- `emails` + `relatives` are THROUGHPUT signals: written on EVERY processed profile,
  new or already-known. Both going to zero for N hours == the pipeline is discarding
  results == CRITICAL, regardless of scraper process liveness.

### Alert logic

- `THROUGHPUT_METRICS = ["emails", "relatives"]` both zero for `ZERO_WRITE_ALERT_HOURS` (3) → **CRITICAL** (the "scrapers alive but writing nothing" failure mode).
- Any single metric zero → **DEGRADED**.
- `new_people` (discovery) legitimately stays zero during re-scrape of known names — do NOT include it in the dead-pipeline test.

## Table sizes & the full-scan trap (as of Aug 26, 2026)

| Table | Rows | Safe to COUNT by timestamp? |
|-------|------|------------------------------|
| `people.people` | ~205M | **NO** — full scan kills the backend |
| `people.phones` | ~20M | **NO** — full scan kills the backend |
| `people.emails` | ~7.6M | yes, with partial index |
| `people.personal_connections` | ~3.1M | yes, with partial index |
| `people.verified_profile_map` | ~308K | yes |

**Never** `COUNT(*)` on `people.people` or `people.phones` without a composite index on
`(source, <timestamp>)`. The Aug 26 spot-check hit `connection slots exhausted` + `server
closed the connection unexpectedly` because it scanned `people.people` (205M) for
`new_people`.

### Partial indexes added (make the counts instant index-only scans)

```sql
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_emails_msv_created
  ON people.emails (created_at) WHERE source = 'msv';
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_pc_msv_verified_created
  ON people.personal_connections (created_at) WHERE source = 'msv_verified';
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_vpm_created
  ON people.verified_profile_map (created_at);
```

`CREATE INDEX CONCURRENTLY` returns before completion on a tight connection pool — after
a foreground timeout, check `pg_stat_activity` for the still-running build, then confirm
with `pg_indexes` before trusting the index exists.

## Connection-pool leak symptom

12 `idle in transaction` connections from `successbrian` accumulated while the scrapers
held transactions open between cycles. This compounds the full-scan problem: when
`max_connections=100` is nearly consumed, even a single new connection fails with
"remaining connection slots are reserved for SUPERUSER". Diagnose with:

```sql
SELECT usename, state, count(*), max(now() - xact_start) AS oldest_txn_age
FROM pg_stat_activity WHERE state='idle in transaction'
GROUP BY usename, state ORDER BY oldest_txn_age DESC;
```

## Verification approach

The spot-check script is at `/home/successbrian/msv_spotcheck.py` (cron
`*/15 * * * *` via `msv_spotcheck.sh`). It has no unit-test harness — the only
meaningful test is running it against live Postgres + systemctl and asserting the
summary header (`MSV SPOT CHECK (writes-based)`) and numeric metric lines appear.
Alert-logic branch coverage was verified by simulating state dicts (Aug-19 zero-write →
CRITICAL; healthy → not dead).
