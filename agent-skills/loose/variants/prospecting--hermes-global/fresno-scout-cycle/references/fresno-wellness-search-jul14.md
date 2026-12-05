# Fresno Wellness Provider Search — July 14, 2026

## Strategy Used
Targeted NPI taxonomy search for health/wellness professionals who align with Dream Big Fresno audience. Unlike broad physician queries, niche taxonomies yield higher-relevance prospects.

## Search Pattern
```bash
curl -sL --compressed -A "Mozilla/5.0" \
  "https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=fresno&taxonomy_description=nutritionist&limit=200&enumeration_type=NPI-1"
```

## Taxonomies Targeted
| Taxonomy | Providers Found | Relevance to Event |
|----------|-----------------|-------------------|
| nutritionist | ~200-300 per city | High - interested in wellness |
| dietitian | ~150-250 per city | High - health focus |
| massage therapist | ~100-200 per city | Medium - health/wellness interest |
| acupuncturist | ~50-150 per city | Medium - alternative wellness |
| physical therapist | ~100-200 per city | Medium - health focused |
| psychologist | ~50-100 per city | Low-medium - stress/wellness |
| chiropractor | ~200-400 per city | High - wellness industry |

## Results (July 14, 2026)
- **Total wellness providers found:** 1,723
- **Cities covered:** Fresno (683), Clovis (321), Madera (234), Visalia (247), Tulare (149), Hanford (99)
- **Pipeline:** 59,082 total prospects for oliabo_fresno

## Implementation Notes

### Working Insert Pattern
```sql
INSERT INTO people.people 
(first_name, last_name, source, sources, city, state, extra_data, created_date)
VALUES (...);
```

### Pipeline Linking Pattern
```sql
INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score, date_entered)
SELECT id, 'oliabo_fresno', 'suspect', city, state, 40, NOW()
FROM people.people p
WHERE p.source = 'wellness_fresno' AND p.state = 'CA'
AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl 
    WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_fresno'
);
```

### Pitfall Encountered
1. **Column schema mismatch:** `people.people` has no `phone` column - phones go in separate `people.phones` table
2. **Permission issues:** Cannot write to `lead_scraper.oliabo_leads` with `successbrian` user; use `people_unified.people` instead
3. **`created_date` default is NULL:** Must explicitly set in INSERT or use NOW()
4. **Email coverage low:** Only 2.5% of Fresno pipeline has emails; enrichment pipeline needed

## Next Actions
- Enrichment via Meghan's people-scout pipeline for emails
- Check for MLM consultants via direct site visits (MLM company consultant finder pages)
- Target fitness/yoga studios, health food stores for additional niche leads