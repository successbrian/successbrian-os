---
name: staging-validation-pipeline
description: "Staging table + validation pipeline for clean data flow."
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Staging + Validation Pipeline

## When to Use

Use this skill when building data pipelines that need:
- **Raw ingestion** from multiple sources without blocking at source
- **Centralized validation** with audit trail and reprocessing capability
- **Clean production tables** that downstream consumers can trust
- **Reprocessing** when validation rules change

## Core Architecture

```
Sources (scrapers, APIs, feeds)
        │
        ▼
┌─────────────────────────────────────┐
│  STAGING TABLE                      │
│  (raw, everything lands here)       │
│  + promotion_status: pending/       │
│    promoted/rejected                │
│  + source_scraper, received_at      │
└─────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────┐
│  VALIDATION PIPELINE (cron)         │
│  • Fetches pending items            │
│  • Runs validation rules            │
│  • Promotes clean → production      │
│  • Rejects bad → rejection log      │
└─────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────┐
│  PRODUCTION TABLE (clean)           │
│  Downstream consumers read here     │
└─────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────┐
│  REJECTION LOG (audit trail)        │
│  Every rejection: rule, reason,     │
│  timestamp, source item             │
└─────────────────────────────────────┘
```

## Key Tables

### Staging Table (mirrors production + tracking columns)
```sql
CREATE TABLE marketplace_listings_staging (
    LIKE marketplace_listings INCLUDING ALL,
    staging_id SERIAL PRIMARY KEY,
    received_at TIMESTAMPTZ DEFAULT NOW(),
    processed_at TIMESTAMPTZ,
    promotion_status VARCHAR(20) DEFAULT 'pending',
    rejection_reason TEXT,
    source_scraper VARCHAR(50)
);
```

### Rejection Log
```sql
CREATE TABLE listing_rejection_log (
    id SERIAL PRIMARY KEY,
    staging_id INT REFERENCES marketplace_listings_staging(staging_id),
    source VARCHAR(50), source_id TEXT, title TEXT,
    price NUMERIC(10,2), deal_tier VARCHAR(50),
    rejection_rule VARCHAR(100), rejection_reason TEXT,
    rejected_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Validation Rules Pattern

Rules are pure functions: `(title: str) -> (rejected: bool, reason: str)`

```python
VALIDATION_RULES = [
    ("io_shield", lambda t: ('io shield' in t.lower() or 'i/o shield' in t.lower(), "I/O Shield blocked")),
    ("eps_cable", lambda t: ('eps 12v power cable' in t.lower() or 'riser to eps' in t.lower(), "EPS 12V Power Cable blocked")),
    ("ram_under_16gb", lambda t: (any(k in t.lower() for k in ['ram','memory','ddr']) and 
         (lambda m: m and float(m.group(1)) < 16)(re.search(r'(\d+(?:\.\d+)?)\s*gb', t.lower())), 
         "RAM under 16GB")),
]
```

## Pipeline Script Template

See `scripts/validate_and_promote.py` — runs every 15 min via cron:
1. Fetch pending staging items (batch size 500)
2. Run all validation rules
3. Promote clean → production table (upsert)
3. Reject bad → rejection log + update staging status
4. Log stats by rule

## Cron Schedule

```bash
# Every 15 minutes — keeps staging queue low
*/15 * * * * python3 /path/validate_and_promote.py >> /var/log/validate_promote.log 2>&1
```

## Scraper Integration

**Scrapers write to staging ONLY** — no filtering logic in scrapers:
```python
# Scraper does NOT filter
cur.execute("""
    INSERT INTO marketplace_listings_staging 
    (source, source_id, title, price, ..., received_at, promotion_status, source_scraper)
    VALUES (%s, %s, %s, %s, ..., NOW(), 'pending', 'scraper_name')
""", (...))
```

**Validation layer owns all filtering** — single source of truth.

## Production Consumer

Downstream jobs (daily monitor, analytics, alerts) read **only** the clean production table:
```sql
SELECT * FROM marketplace_listings 
WHERE discount_pct >= 50 AND status = 'active'
```

## Reprocessing

When rules change:
```sql
-- Reset items for re-validation
UPDATE marketplace_listings_staging 
SET promotion_status = 'pending', rejection_reason = NULL 
WHERE promotion_status IN ('promoted', 'rejected');
```
Then pipeline re-runs with new rules.

## Pitfalls

1. **Don't filter at scraper** — leads to duplicated logic, drift, missed items
2. **Don't delete from staging** — keep for reprocessing, audit
3. **Don't skip rejection log** — essential for debugging, metrics
4. **Do use ON CONFLICT in production upsert** — handles re-promotion gracefully
5. **Do index staging by status + received_at** — fast pending fetches
6. **Do index production by discount_pct + status** — fast consumer queries

### Concrete bugs hit building this pipeline (Aug 2026)

7. **`LIKE source_table INCLUDING ALL` copies the primary key too.** When you create the staging table with `LIKE marketplace_listings INCLUDING ALL` and then `ADD COLUMN staging_id SERIAL PRIMARY KEY`, Postgres raises `ERROR: multiple primary keys for table ... are not allowed`. The copied pkey name is also unpredictable (often not the source table's constraint name), so `DROP CONSTRAINT` on the expected name fails with "does not exist, skipping". **Fix:** write the staging columns out explicitly (do NOT use `LIKE ... INCLUDING ALL`), then `ADD COLUMN staging_id SERIAL PRIMARY KEY` cleanly. If you must use `LIKE`, use `LIKE ... INCLUDING DEFAULTS` (no constraints) instead of `INCLUDING ALL`.

8. **psycopg2 mixed placeholder formats crash the upsert.** A query that mixes positional `%s` (e.g. `WHERE id = %s`) with named `%(name)s` placeholders (e.g. `SET col = %(col)s`) raises `psycopg2.ProgrammingError: argument formats can't be mixed`. This bites when the SET clause is generated with named params but the WHERE clause is hand-written with `%s`. **Fix:** pick one style for the whole statement — change `WHERE id = %s` to `WHERE id = %(id)s` and pass `id` inside the dict.

9. **FK cleanup ordering.** If `listing_rejection_log` has `FOREIGN KEY (staging_id) REFERENCES marketplace_listings_staging`, then `DELETE FROM marketplace_listings_staging` FIRST raises `violates foreign key constraint`. **Fix:** delete from the referencing table first (`DELETE FROM listing_rejection_log; DELETE FROM marketplace_listings_staging;`). Same applies to any audit/history table that references the staging row.

10. **Upsert `is_new` detection:** the `INSERT ... RETURNING id` path gives `is_new=True`; the `UPDATE ... WHERE id = %(id)s` path gives `is_new=False`. Verify both return the SAME id across an insert-then-update round-trip — a mismatch means the update is inserting a duplicate instead of hitting the existing row.

## References

- `references/filter-rules.md` — detailed filter rule implementations
- `references/table-schemas.md` — complete DDL for staging, production, rejection log
- `references/cron-patterns.md` — scheduling patterns for validation pipeline
- `references/dropdown-scam-detection.md` — multi-variation dropdown bait detection rules and test cases
- `references/ebay-browse-api-itemid.md` — eBay Browse API itemId format, scraper integration, and defense-in-depth

## Scripts

- `scripts/validate_and_promote.py` — main pipeline entry point
- `scripts/test_filters.py` — unit tests for validation rules

## Templates

- `templates/staging_table.sql` — staging table DDL
- `templates/rejection_log.sql` — rejection log DDL
- `templates/validation_pipeline.py` — pipeline skeleton