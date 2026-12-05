# Wellness Source Email Gap Analysis (Jul 20, 2026)

## Problem

The `wellness_fresno` source contains 1,723 leads but **0 with verified emails**. This is a high-priority enrichment gap.

## Numbers (Jul 20, 2026)

| Source | Lead Count | With Email | Gap |
|--------|------------|------------|-----|
| wellness_fresno | 1,723 | 0 | 100% |
| npi_fresno_metro | 24,550 | 59 | 99.8% |
| msv_verified | 87,458 | 76,410 | 12.7% |

## Known MLM Consultants in wellness_fresno

These 8 individuals have verified MLM company associations but require email enrichment:

| Name | Company | City |
|------|---------|------|
| Cristi Newport | Arbonne | Fresno |
| Jeannie Siroky | Norwex | Fresno |
| Diana Sandoval | Scentsy | Fresno |
| Carrie Minturn | Norwex | Fresno |
| Ashley Wandzell | Scentsy | Fresno |
| Johanna Chepernich | Norwex | Fresno |
| Kristin Glass | Arbonne | Fresno |
| Mario Olmos | Herbalife | Fresno |

## Enrichment Strategy

1. Pass names to Meghan's people-scout pipeline for email discovery
2. Target: `status='pending'` → enrichment → `status='enriched'`
3. Priority: These 8 have MLM company tags in `occupation` or `mlm_companies` fields

## Query to Identify Candidates

```sql
SELECT p.first_name, p.last_name, p.city, p.occupation
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
  AND p.state = 'CA'
  AND (p.occupation ILIKE '%Arbonne%' OR p.occupation ILIKE '%Norwex%' OR
       p.occupation ILIKE '%Herbalife%' OR p.occupation ILIKE '%Scentsy%' OR
       p.occupation ILIKE '%Beachbody%' OR p.occupation ILIKE '%Monat%')
  AND NOT EXISTS (
    SELECT 1 FROM people.emails e WHERE e.person_id = p.id
  );
```

## Cross-Reference

See `references/mlm-consultants-verified-jul15.md` for the original MLM consultant discovery patterns.