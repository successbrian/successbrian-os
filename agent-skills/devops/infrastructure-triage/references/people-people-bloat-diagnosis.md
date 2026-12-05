# people_unified / people.people Bloat & Write-Contention Diagnosis (Aug 21 2026)

## Ground truth (corrects common mis-assumptions)

- `people_unified` is a **separate 245 GB PostgreSQL database**, NOT a schema or table.
- The hot table is **`people.people`** (schema `people`), ~207M live rows.
- `public.people` also exists (in `ecosystem_central`) and is a DIFFERENT, much smaller table.
  Do not confuse them — the big one is `people_unified` DB → `people` schema → `people` table.

### Live stats (Aug 21 2026)
| Metric | Value |
|---|---|
| n_live_tup | 207,187,930 |
| n_dead_tup | 6,802,764 |
| total relation | 146 GB (71 GB table + 73 GB indexes) |
| last_autovacuum | NULL — never run |
| last_autoanalyze | NULL |

### Root cause of "stuck queries / high compute" — NOT a missing ingestion buffer
The real problems, in priority order:
1. **Index bloat:** 26 indexes on `people.people`, of which **5 are INVALID** and many are
   redundant (4 GIN indexes on `tags`, 2+ btree on `source`, 2 on `city`, 2 GIN on
   `extra_data`, 5 name-shaped). Every INSERT must maintain ~21 valid indexes = 73 GB of
   index churn. This is the primary write-contention amplifier.
2. **autovacuum never fires:** `autovacuum_vacuum_scale_factor=0.2` on a 207M-row table means
   it only triggers at ~41M dead tuples. 6.8M dead tuples already sit un-reclaimed.
3. **`shared_buffers = 128 MB`** — stock default, absurdly low for a 245 GB DB.
4. **No PgBouncer** — not installed. (Connections were NOT the bottleneck: 23/100 used.)
5. **Scrapers do single-row INSERTs + heavy `ON CONFLICT DO NOTHING`** (emails, phones,
   personal_connections, verified_profile_map, tasks) — no `executemany`/`execute_values`/`COPY`.

### The ingestion buffer ALREADY EXISTS (Gemini assumed it didn't)
- `people.insert_queue` (9,249 rows, 0 pending, last processed Aug 13 — 8 days idle).
- `people.scraped_profiles` (0 rows, unused).
The staging pattern was built but is NOT wired in — scrapers write directly to `people.people`
and child tables. Fix = route through the existing `insert_queue`, not build a new table.

## Fix order (Altair's assessment — verified schema, not speculative)
1. **Drop 5 INVALID indexes + redundant duplicates** → target ~8 indexes, not 26.
   List of invalid: `idx_people_created_date`, `idx_people_extra_data_gin`,
   `idx_people_source_ccold`, `idx_people_tags_gin`, `idx_people_tags_gin_ccnew`.
2. **Per-table autovacuum tuning:** `ALTER TABLE people.people SET (autovacuum_vacuum_scale_factor=0.01, autovacuum_vacuum_threshold=5000);` and raise `autovacuum_max_workers` to 6–8.
3. **VACUUM (ANALYZE) people.people** (never done) or `pg_repack` if downtime unacceptable.
4. **Raise `shared_buffers`** to ~25% of server RAM; `work_mem` 16–32 MB; `maintenance_work_mem` 1–2 GB.
5. **Install PgBouncer** (transaction pooling) in front of scraper connections.
6. **Re-route scrapers through `insert_queue`** with a batch flush worker (execute_values/COPY) every 30–60s.

## Diagnostic queries used (reusable)
```sql
-- Is people_unified a DB or schema? (it's a DB)
SELECT datname, pg_size_pretty(pg_database_size(datname)) FROM pg_database ORDER BY pg_database_size(datname) DESC;

-- Which tables are biggest in a DB?
SELECT schemaname, relname, pg_size_pretty(pg_total_relation_size(schemaname||'.'||relname)) AS total,
       n_live_tup, n_dead_tup, last_autovacuum, last_autoanalyze
FROM pg_stat_user_tables
WHERE relname = 'people' AND schemaname = 'people';   -- note: pg_stat_user_tables has no 'tablename' column; use relname

-- List all indexes on a table with validity flag
SELECT indexrelid::regclass AS idx, indisvalid AS valid
FROM pg_index WHERE indrelid = 'people.people'::regclass ORDER BY indisvalid, idx::text;

-- Index definitions (to spot duplicates)
SELECT indexname, indexdef FROM pg_indexes WHERE schemaname='people' AND tablename='people' ORDER BY indexname;

-- Autovacuum + memory config
SHOW autovacuum_vacuum_scale_factor; SHOW shared_buffers; SHOW work_mem; SHOW max_connections;

-- Scraper write pattern (grep source, not DB)
grep -nE "INSERT|ON CONFLICT|executemany|execute_values|COPY" /home/people_enricher/scrapers/msv/msv_scraper.py
```

## Pitfalls
- `pg_stat_user_tables` has **`relname`**, not `tablename`. `reltuples` lives in `pg_class`
  (alias `c.reltuples`), not in the stats view. Joining both on `c.oid = s.relid` is the
  standard bloat query.
- Querying `\d people.people` from the WRONG database returns nothing or wrong schema — always
  `psql -d people_unified` for the big table, `-d ecosystem_central` for `public.people`/`action_items`.
- `\dn people*` only works in the DB that actually has the schema. `people_unified` DB carries
  the `people` schema; `ecosystem_central` DB carries a different, sparse `people` schema (org_tasks, organizations only).
- Index maintenance on `people_unified` is impossible during normal operation (enrichment
  workers hold `idle in transaction` connections that block DDL). See the REINDEX orphan
  cascade note in the parent SKILL.md — stop workers before any DROP INDEX/VACUUM FULL.
- "people_unified.people COUNT(*) times out (205M rows)" is a known recurring symptom — the
  table has never been vacuumed and carries redundant indexes; a full COUNT is a sequential scan.

## EXECUTED Aug 21 2026 (post-diagnosis)

### The 8 safe indexes actually dropped (verified names — note the `idx_people_` prefix)
5 INVALID (all 0 scans): `idx_people_created_date`, `idx_people_extra_data_gin`,
`idx_people_source_ccold`, `idx_people_tags_gin`, `idx_people_tags_gin_ccnew`.
3 valid-but-zero-scan duplicates: `people_new_extra_data_idx` (sibling `idx_people_extra_data`
has 11 scans), `people_new_msv_date_idx` (sibling `idx_people_msv_date_notnull` has 1257),
`people_new_tags_idx` (sibling `idx_people_tags_geo` has 84).

Result: index footprint on `people.people` **73 GB → 61 GB** (12 GB reclaimed instantly).
18 actively-scanned indexes left untouched.

### DO-NOT-DROP trap (verified with idx_scan)
These look redundant but are BOTH actively used — a blind "dedupe" pass would hurt real queries:
- `idx_people_source` (3277 scans) AND `people_new_source_idx` (4024 scans, 3.5B tuple reads)
- `idx_people_city_lower` (2239) AND `people_new_city_idx` (285)
- five name-shaped indexes (`idx_people_name_lower` 49626, `idx_people_name_lower_concat`
  136820, `idx_people_full_name_lower` 2283, `idx_people_name_state` 21889,
  `people_new_last_name_first_name_idx` 35) — all have real traffic.

### pg_repack status (Aug 21)
- NOT installed: `pg_available_extensions` returns 0 rows, binary absent.
- Package `postgresql-16-repack` 1.5.0 IS available in Ubuntu universe, matches PG 16.14.
  Install: `sudo apt-get install -y postgresql-16-repack`
- Run (online-safe, won't halt scrapers): `pg_repack -h /var/run/postgresql -U successbrian -d people_unified -t people.people --jobs 4 --no-kill-backend`
- `--no-kill-backend` makes it WAIT for long-running scraper transactions instead of cancelling them — required with 4 msv + 4 verified-msv scrapers live.
- Storage: PG data dir `/var/lib/postgresql/16/main` = 235 GB on root (1.8 TB fs, 561 GB free at check). A repack shadow copy of the 135 GB relation needs ~150 GB — plenty of headroom.
- `VACUUM (ANALYZE)` alone will NOT reclaim disk (marks tuples reusable, doesn't shrink files). `VACUUM FULL` reclaims but takes an exclusive lock (halts scrapers for hours). pg_repack is the online-safe choice.

### shared_buffers correction
Host has 90 GiB RAM but 56 GiB already in swap. Gemini's `shared_buffers = 16GB` is too
aggressive; use **8 GB** (`effective_cache_size = 24GB`) instead. Check `free -h` before
sizing shared_buffers — "25% of RAM" assumes the box isn't already memory-pressured.

### Dedup key decision (unresolved, needs Brian)
Adding a partial UNIQUE index on `lower(primary_email) WHERE primary_email IS NOT NULL` is
faster for the flush worker BUT risks grinding on 207M rows then failing on a duplicate.
Safer: mirror the live scraper's application-side dedup (name+city+state). The corrected
flush worker in this session uses name+city+state + `NOT EXISTS` guard, and maps
`insert_queue.email → people.people.primary_email` (no `email`, `created_at`, `updated_at`,
or `phone` columns on `people.people`).
