# Fast Pipeline Queries for Large Pipelines (400K+)

The standard pipeline-assessment queries (CASE score tier, COUNT(DISTINCT) email
coverage) timeout at 15-60s when `people.pipelines` has 400K+ rows joined with
`people.people`. Below are the **individual fast queries** verified to work on
the `oliabo_atlanta` pipeline (420,025 entries, Jul 12, 2026).

## 1. Pipeline Total (always fast — single table)

```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';
```
→ Returns instantly. ⏱ ~0.1s

## 2. Pipeline Status Breakdown (always fast — single table)

```sql
SELECT status, COUNT(*) FROM people.pipelines
WHERE pipeline = 'oliabo_atlanta' GROUP BY status;
```
→ Returns instantly. ⏱ ~0.2s

## 3. Score Tier Distribution (fast per-tier — do NOT use CASE)

**Slow (timeouts at 400K):**
```sql
SELECT CASE WHEN p.lead_score >= 90 THEN 'Elite' ... END as tier, COUNT(*)
FROM people.people p JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta' GROUP BY 1;
-- ⏱ TIMEOUT (>15s)
```

**Fast (individual queries — sum after):**
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta' AND p.lead_score >= 90;                    -- Elite

SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND p.lead_score >= 70 AND p.lead_score < 90;                                  -- Strong

SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND p.lead_score >= 50 AND p.lead_score < 70;                                  -- Good

SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND p.lead_score >= 40 AND p.lead_score < 50;                                  -- Baseline

SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND (p.lead_score < 40 OR p.lead_score IS NULL);                               -- Weak
```
⏱ Each: ~20-60s on 420K pipeline. The `IS NULL` query is the slowest.

**Sanity check:** Sum all five counts. Compare against pipeline total. If sum < total,
the shortfall is NULL lead_score people who need a separate null-only query.

## 4. Email Coverage (individual DISTINCT queries)

**Slow (timeouts at 400K):**
```sql
SELECT COUNT(DISTINCT e.person_id) / COUNT(DISTINCT p.id) ...
-- ⏱ TIMEOUT (>30s)
```

**Fast (individual DISTINCT queries, separate calls):**
```sql
-- Total unique people in pipeline
SELECT COUNT(DISTINCT pl.person_id) FROM people.pipelines pl
WHERE pl.pipeline = 'oliabo_atlanta';

-- People with an email address
SELECT COUNT(DISTINCT e.person_id) FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta';
```
⏱ Total unique: ~1-5s. People with email: ~30-60s (JOIN with emails table).

**Formula:** `email_pct = (with_email_count / total_unique_count) * 100`

## 5. Email Tracking (single table — always fast)

```sql
SELECT et.event_type, COUNT(*) FROM people.email_tracking et
JOIN people.pipelines pl ON pl.person_id = et.person_id
WHERE pl.pipeline = 'oliabo_atlanta'
GROUP BY et.event_type ORDER BY COUNT(*) DESC;
```
⏱ ~30-60s (JOIN with email_tracking). Use this for sent/open/reply counts.

But the individual count per event type also works:
```sql
SELECT COUNT(*) FROM people.email_tracking et
JOIN people.pipelines pl ON pl.person_id = et.person_id
WHERE pl.pipeline = 'oliabo_atlanta' AND et.event_type = 'sent';
```

## 6. Ready-to-Send Count

```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND p.lead_score >= 40
  AND NOT EXISTS (
    SELECT 1 FROM people.email_tracking et
    WHERE et.person_id = p.id AND et.event_type = 'sent'
  );
```
⏱ ~30-60s at 420K. The NOT EXISTS subquery is the bottleneck.

## 7. Upcoming Events (always fast)

```sql
SELECT event_name, event_date, venue FROM people.events
WHERE pipeline = 'oliabo_atlanta' AND event_date >= CURRENT_DATE
ORDER BY event_date LIMIT 15;
```
⏱ ~0.1s

## Known Working Numbers (Atlanta, Jul 12 2026)

| Metric | Value | Query Time |
|--------|-------|-----------|
| Pipeline total | 420,025 | 0.1s |
| All suspect | 420,025 | 0.2s |
| Elite (90+) | 37,355 | 25s |
| Strong (70-89) | 2,119 | 20s |
| Good (50-69) | 66,673 | 30s |
| Baseline (40-49) | 144,376 | 40s |
| Weak (<40 or null) | 169,502 | 60s |
| Sent emails | 102,712 | 30s |
| Opened | 4 | 30s |
| Unique people | 383,588 | 5s |
| People with email | 41,236 | 45s |
| Email coverage % | 10.8% | calc |
| Ready to send (≥40, unsent) | 244,763 | 45s |
