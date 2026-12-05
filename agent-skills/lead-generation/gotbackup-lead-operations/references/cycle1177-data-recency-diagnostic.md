# Data Recency Quality Collapse — Diagnostic Guide

**Discovered**: Cycle #1177, Sep 18 2026
**Trigger**: 0/0 verified prospects despite SQL filter correct AND infrastructure healthy
**Distinction**: Different from SQL filter bug (Cause 2) and infrastructure failure (Cause 1) — see Systemic Zero-Prospect Events pitfall in SKILL.md

## The Mechanism

Cycle scripts query `ORDER BY id DESC LIMIT 100` per source. If the latest import batch is uniformly contaminated (government employees, corporate join errors, placeholders), ALL 100 records fail Python validation. Valid records exist deep in the DB but are below the query cutoff.

## Diagnosis — Per-Source Cascading SQL

Run these for EACH source in the cycle's SOURCES list. Replace `SOURCE_NAME` and adjust the SQL filter to match the script's `SQL_FREE_EMAIL_FILTER` and `is_bad_email()` logic.

### Step 1: Total non-free after SQL filter
```sql
SELECT COUNT(*) FROM people.people
WHERE source = 'SOURCE_NAME'
AND primary_email !~* '(gmail|yahoo|hotmail|aol|outlook|live|msn|icloud|me|mac|protonmail|inbox|gmx|comcast|verizon|earthlink|juno|bellsouth|sbcglobal|att)\.com$';
```

### Step 2: After removing gov/corp/role domains
```sql
SELECT COUNT(*) FROM people.people
WHERE source = 'SOURCE_NAME'
AND primary_email !~* '(gmail|yahoo|...)\.com$'
AND primary_email !~ '@.*\.gov$'
AND primary_email !~ '@.*\.us\.com$'
AND primary_email !~ '@.*(co|ci|lib|k12|isd)\.[a-z]{2}\.us$'
AND lower(primary_email) !~ '@(info|support|contact|admin|sales|billing|help|team|staff|office|noreply|no-reply|donotreply|users.noreply|github|sentry)\.'
AND primary_email !~ '@(gmail|yahoo|...)\.(com|net|co\.uk)'
AND primary_email !~ '\.(gov|org|edu|net)$'
AND primary_email !~ '@.*\.app$'
AND primary_email !~ '@localhost|@.*\.local';
```

### Decision Matrix

| Step 2 count | Step 3 (top 100 valid) | Diagnosis | Fix |
|---|---|---|---|
| High (thousands) | 0 | ORDER BY contamination | Batch-query + Python validation |
| High | Low (<5) | Source degrading at top | Increase LIMIT, skip bad batch |
| Low (<100) | 0 | Source depleted | Pause/retire source |
| High | High (>10) | Bug in script logic | Fix cycle script |

## Real Numbers — cslb_contractors (Cycle #1177 Sep 18)

| Metric | Count |
|---|---|
| Total records with email | 21,965 |
| After SQL_FREE_EMAIL_FILTER | 11,558 |
| After ALL Python validation | 7,398 (64%) |
| Cycle queried (top 100 by ID DESC) | 0 valid |
| Valid in top 100 | 0 (all 100 rejected) |

**Conclusion**: 7,398 valid records existed but were below the query cutoff.

## Fix: Batch-Query Pattern

Query 500 records, run Python validation, take first 10 valid. Replace `ORDER BY id DESC LIMIT 100` with larger batch + validation loop.

## When to Suspect This Cause

- Cycle returns 0/0 across ALL sources
- SQL filter verified populated (not empty)
- Infrastructure healthy (no service_down alerts)
- >50% of sources show 100% rejection
- Valid records exist in DB (confirmed by cascading SQL)
