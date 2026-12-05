# Nashville Event Verification — Jul 20, 2026

## Scout Status
- **oliabo-nashville**: OFFLINE (host=k11-alpha, role=city-scout, pipeline=0)
- **oliabo-fresno**: Active (renamed from oliabo-nashville)

## Event Investigation

### database query
```sql
SELECT event_name, event_date, city, state, is_active
FROM people.events
WHERE (state = 'TN' OR city ILIKE '%nashville%' OR city ILIKE '%brentwood%')
  AND event_date = '2026-08-15';
```

### Results
**No August 15, 2026 event found in Nashville/Brentwood/TN.**

The only TN events in the database:
- Oliabo Brentwood TN — June 26, 2026 (completed)
- HoneyFire BBQ Enrichment — July 9, 2026 (non-Oliabo enrichment)
- BBQ Directory Sources Logged — July 9, 2026 (research)
- Taco Directory Sources Logged — July 9, 2026 (research)

### TN Contamination in Fresno Pipeline
`SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'TN'` → **25 leads**

These are non-wellness/non-MLM leads, not suitable for cross-promo.

## Conclusion
**No Nashville scout directives apply.** The Nashville scout is offline with zero leads. Focus remains on Fresno pipeline for Dream Big Fresno (Aug 15, 2026).