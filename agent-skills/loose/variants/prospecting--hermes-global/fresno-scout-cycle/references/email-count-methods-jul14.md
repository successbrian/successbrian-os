# Email Count Methods — Fresno Pipeline (Jul 14, 2026)

## Two Valid Count Methods

The `people_unified` database offers two ways to count emails on the oliabo_fresno pipeline:

### Method 1: Emails Table (Baseline)
```sql
SELECT COUNT(DISTINCT e.person_id)
FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno';
```
**Result:** 38 records (0.1% coverage)

### Method 2: Primary Email Field (Broader)
```sql
SELECT COUNT(*)
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' 
AND p.primary_email IS NOT NULL;
```
**Result:** 1,668 records

## Recommendation

Use **Method 1** (emails table) for cycle reporting to maintain consistency with the historical 0.1% coverage baseline. The emails table count is the canonical "enrichment status" metric.

Method 2 can timeout on large pipelines due to JOIN performance. If timeouts occur, fall back to the primary_email method for approximate counts.

## Atlanta Scout Status Update

As of Jul 14, 2026: `oliabo-atlanta` is **offline** on the hub with last heartbeat at 1784020304. This creates a cross-promotion opportunity — Atlanta prospects could be offered travel incentives to attend Dream Big Fresno.