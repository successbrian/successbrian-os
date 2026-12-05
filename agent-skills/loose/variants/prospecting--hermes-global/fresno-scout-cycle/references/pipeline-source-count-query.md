# Pipeline Source Count Query — Verified Pattern

**TL;DR:** `source` is NOT on `people.pipelines`. JOIN to `people.people` to get source counts.

## The Schema Trap

| Table | Has `source`? | Key Columns |
|-------|---------------|-------------|
| `people.people` | ✅ `source` (text) + `sources` (text[]) | `id`, `first_name`, `last_name`, `city`, `state`, `occupation`, `lead_score` |
| `people.pipelines` | ❌ No `source` column | `id`, `person_id`, `pipeline`, `status`, `lead_score`, `city`, `state` |

## Correct Query — Source Distribution

```sql
SELECT ppl.source, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people ppl ON pl.person_id = ppl.id
WHERE pl.pipeline = 'oliabo_fresno' AND ppl.source != ''
GROUP BY ppl.source
ORDER BY cnt DESC;
```

### Verified Output (Jul 14, 2026 — 14,379 pipeline)

```
fresno_search|6441
irs990|3477
npi_fresno|1668
thatsthem_relative|994
fec_donor_2010|648
thatsthem_split|576
(empty)|426
fec_donor_2014|110
fresno_searxng|8
```

## Correct Query — Count by Single Source

```sql
SELECT COUNT(*)
FROM people.pipelines pl
JOIN people.people ppl ON pl.person_id = ppl.id
WHERE pl.pipeline = 'oliabo_fresno' AND ppl.source = 'fresno_search';
```

## Emails Count — Avoid Table-Wide Timeout

`SELECT COUNT(*) FROM people.emails` **times out** (6M+ rows, 15s timeout).
Use a JOIN-limited count instead:

```sql
-- Works — filtered to pipeline subset
SELECT COUNT(DISTINCT e.person_id)
FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno';
```

Fresno pipeline has 37 emails attached (as of Jul 14, 2026).

## Score Tiers with NULL Gap

Always include a NULL-score query. SQL comparisons with NULL produce NULL, not TRUE/FALSE:

```sql
-- Tier A (60+)
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND lead_score >= 60;

-- Tier B (40-59)
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND lead_score >= 40 AND lead_score < 60;

-- Tier C (<40, non-null)
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND lead_score < 40 AND lead_score IS NOT NULL;

-- NULL scores (often persistent at ~1,188)
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND lead_score IS NULL;
```

Consistency check: `total = tier_a + tier_b + tier_c + null_scores`.
