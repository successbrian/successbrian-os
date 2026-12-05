# Serendipity Mini-Dig Pipeline Diagnosis

Diagnostic queries and troubleshooting for the serendipity capture → dig → integration pipeline. Used when the pipeline is stagnant or producing poor-quality results.

## Prerequisites

If `psql` fails with `connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed`:
```bash
PGPORT=5432 PGHOST=127.0.0.1 psql -U successbrian -d ecosystem_central -c "..."
```
Always verify with `pg_lsclusters` — the PGPORT env var may be stale from a previous cluster config.

## Pipeline Health Checks

### 1. Capture Queue Status
```sql
SELECT status, count(*) FROM altair.serendipity_captures GROUP BY status;
```
- **Healthy**: Mix of `captured` (pending) and `completed`
- **Drained**: All `completed` — no new captures from extractor

### 2. Dig Queue Status
```sql
SELECT status, count(*) FROM altair.mini_deep_digs GROUP BY status;
```
- **Healthy**: Has `pending` digs from scheduler
- **Drained**: All `completed` — scheduler not launching new digs

### 3. Revenue Potential Distribution
```sql
SELECT revenue_potential, count(*) FROM altair.mini_deep_digs GROUP BY revenue_potential;
```
- **Concern**: All `low` or `none` — extractor generating false positives
- **Good**: Any `medium` or `high` (must clear $150/txn floor)

### 4. Dig Quality — Completion Time
```sql
SELECT id, dig_topic, started_at, completed_at,
  EXTRACT(EPOCH FROM (completed_at - started_at)) as seconds
FROM altair.mini_deep_digs ORDER BY completed_at DESC LIMIT 5;
```
- **Red flag**: <30 seconds per dig — model delegation broken
- **Expected**: Minutes per round for proper 4-round protocol

### 5. Integration Backlog
```sql
SELECT count(*) FROM altair.mini_deep_digs
WHERE status='completed' AND completed_at > NOW() - INTERVAL '24 hours';
```
If this is >0 and ecosystem_integration.py shows 0 processed, check deduplication logic.

### 6. Check for False Positive Captures
```sql
SELECT id, source_research_id, side_finding_title, source_url, priority
FROM altair.serendipity_captures
WHERE side_finding_title LIKE '%mineral opportunity%'
  AND source_url NOT LIKE '%blm.gov%'
  AND source_url NOT LIKE '%gov%'
ORDER BY created_at DESC LIMIT 10;
```
False positives: chiropractors, dentists, realtors flagged as mineral opportunities.

## Common Failures

### PGPORT Mismatch
- **Symptom**: `psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed`
- **Fix**: `PGPORT=5432 PGHOST=127.0.0.1`
- **Root cause**: Stale env var from previous cluster config

### Extractor False Positives
- **Symptom**: Captures titled "Potential mineral opportunity detected" from source URLs like coldwellbankerhomes.com, health.usnews.com, insurance.wa.gov
- **Cause**: LLM side-finding detector in `serendipity_extractor.py` matches incidental keywords without source-type validation
- **Detection**: Query captures where domain doesn't match finding topic
- **Fix**: Check extractor prompt for source-type guardrails; priority 8-9 from .com/.edu service pages are usually false positives

### Dig Runner Broken Delegation
- **Symptom**: Digs complete in ~3 seconds, findings are dictionary/Wikipedia definitions, `model_used = "multi_source"`
- **Cause**: `mini_deep_dig_runner.py` using web extraction fallback instead of model delegation
- **Verification**: Check `key_findings` contain specific data points (claim numbers, company names, dollar amounts), not generic facts
- **Check**: Query `mini_deep_dig_rounds` for round duration and content quality
