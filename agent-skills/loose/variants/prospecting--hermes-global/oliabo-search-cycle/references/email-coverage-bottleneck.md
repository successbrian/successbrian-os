# Email Coverage Bottleneck — Observed Jul 14, 2026

## Symptom

Pipeline shows high lead counts but email coverage remains critically low (0.1-1.0%).

| Scout | Pipeline | Emails | Coverage % |
|-------|----------|--------|------------|
| oliabo-fresno | 37,727 | 37 | 0.1% |
| oliabo-atlanta | ~48K | ~180 | ~0.4% |

## Detection

```sql
-- Email coverage percentage
SELECT 
    COUNT(*) FILTER (WHERE pl.pipeline = 'oliabo_fresno') as total,
    COUNT(DISTINCT e.person_id) FILTER (WHERE pl.pipeline = 'oliabo_fresno') as with_email,
    ROUND(COUNT(DISTINCT e.person_id)::decimal / COUNT(*) * 100, 2) as coverage_pct
FROM people.pipelines pl
LEFT JOIN people.emails e ON e.person_id = pl.person_id;
```

## Root Causes

1. **NPI Registry API returns phones only** — No email addresses in the response
2. **Search engine results (SearXNG/DDG)** often yield public profiles without verified emails
3. **Cross-city contamination** — Chicago/Nashville sources brought leads that were already processed (emails stripped during transit)

## Workaround Pattern

When running scout cycles, report BOTH the raw count AND email coverage percentage. The bottleneck is most visible after cross-city contamination cleanup.

Include in cycle report:
- `email_coverage_pct`: calculated value
- `emails_attached`: raw count
- Flag if coverage < 5%

## Recovery

Use `lead-finding-free-sources` skill techniques:
- social-vetting to find Instagram/Facebook for leads
- holehe to verify email existence
- Manual enrichment for high-score leads only (lead_score >= 50)