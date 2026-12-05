# Worked Example: people_unified 207M-row bloat (Aug 2026)

Full real-world case that motivated `postgres-database-verification`.

## The situation

- `people_unified` is a **245 GB database** (NOT a schema, NOT a table). Gemini Pro kept calling it a "table" — that conflation caused a wrong migration plan.
- The hot table is `people.people` (schema `people`), **207,187,930 live rows**, 6.8M dead tuples.
- Relation size: 146 GB total = 71 GB table + 73 GB indexes. **Indexes larger than the table.**
- `last_autovacuum` = NULL — the table had **never been vacuumed**.

## Root causes found (in order of impact)

1. **26 indexes on one table**, of which **5 were INVALID** (`indisvalid = false`) and several more were zero-`idx_scan` duplicates:
   - INVALID: `idx_people_created_date`, `idx_people_extra_data_gin`, `idx_people_source_ccold`, `idx_people_tags_gin`, `idx_people_tags_gin_ccnew`
   - Valid-but-zero-scan duplicates: `people_new_extra_data_idx`, `people_new_msv_date_idx`, `people_new_tags_idx`
   - FOUR GIN indexes on `tags` alone; two on `source`; two on `city`; two on `extra_data`; five name-shaped indexes.
2. **autovacuum never firing** — `autovacuum_vacuum_scale_factor = 0.2` on 207M rows = trigger at ~41M dead tuples. Effectively disabled.
3. **`shared_buffers = 128 MB`** (stock default) on a 245 GB database — catastrophic cache hit rate.
4. **No PgBouncer** — `max_connections = 100`, 23 used, so connections weren't the bottleneck, but no pooling existed either.
5. **Scrapers doing single-row INSERTs with heavy `ON CONFLICT DO NOTHING`** against ~21 valid indexes → write amplification.

## The fix order that worked

1. **Verify schema first** — `information_schema.columns` + `pg_indexes` + `pg_index` (indisvalid/indisunique) + `pg_stat_user_indexes` (idx_scan). This is what caught the hallucinated names.
2. **Drop 8 safe indexes** (5 invalid + 3 zero-scan dupes) in a single transaction. Result: index footprint 73 GB → 61 GB instantly, zero query impact because all 8 had `idx_scan = 0`.
3. **Per-table autovacuum tuning** (`scale_factor = 0.005`, threshold 5000) — instant, no restart.
4. **pg_repack for online reclaim** (chosen over `VACUUM FULL` to avoid the exclusive lock halting live scrapers). Package `postgresql-16-repack` 1.5.0 matches PG 16.14.
5. **shared_buffers 128 MB → 8 GB** (not 16 GB — host had 90 GB RAM but 56 GB already in swap).

## The key hallucination that bit us twice

- **Gemini Pro** wrote migration SQL assuming a `people_unified` schema/table.
- **DealsDesk (Nemotron)** wrote `INSERT INTO dealsdesk.sourcing_strategies (name, category, target_price_min, ...) ON CONFLICT (name)` — but `sourcing_strategies` has NO `name`, `target_price_min`, `active`, `search_keywords`, or `parsed_specs` columns; the real columns are `category, subcategory, target_items, local_price_range, resale_price_range, margin_pct, source_platforms, flip_strategy, priority, status, notes`. Its `ON CONFLICT (name)` was impossible (only unique index is pkey on `id`).

Lesson: **a big general model with no DB access will write confident, plausible, wrong SQL.** The fix is never "get a bigger model" — it's "verify against the live schema" (and, in the multi-agent case, have a model WITH `psql` access — like Altair — validate before anything commits).

## Useful one-liners used

```bash
# verify columns
psql -h /var/run/postgresql -U successbrian -d people_unified -c \
  "SELECT column_name FROM information_schema.columns WHERE table_schema='people' AND table_name='people' ORDER BY ordinal_position;"

# index usage (evidence for safe drops)
psql -h /var/run/postgresql -U successbrian -d people_unified -c \
  "SELECT indexrelid::regclass, idx_scan FROM pg_stat_user_indexes WHERE relname='people' AND schemaname='people' ORDER BY idx_scan;"

# validity
psql -h /var/run/postgresql -U successbrian -d people_unified -c \
  "SELECT indexrelid::regclass, indisvalid, indisunique FROM pg_index WHERE indrelid='people.people'::regclass;"

# dry-run an insert before committing
psql ... -c "BEGIN; <sql> ROLLBACK;"

# superuser (peer auth) when table is owned by postgres/altair
sudo -u postgres psql -d ecosystem_central -c "..."
```

## Scraper write-pattern note

Live scraper fleet on K11-Alpha is **systemd services**, not n8n: `msv-scraper@1..4`, `verified-msv-scraper@1..4`, `msv-firefox@1..4`, `thatsthem-scraper@1..2`, `holehe-turbo-vera`, `lead-scraper`. n8n exists only as a Docker container (`n8n-fresno`) for a separate Fresno campaign workload — don't conflate the two when planning scraper migrations.
