# Atlanta → Fresno Cross-City Pivot (Jul 20, 2026)

## Scenario
When Atlanta scout pipeline (oliabo_atlanta) is empty but needs to support Dream Big Fresno (Aug 15, 2026), seed from the existing oliabo_fresno metropolitan pipeline.

## Pivot Query Pattern

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, source)
SELECT p.id, 'oliabo_atlanta', 'prospect', 'npi_chiropractor'
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) = 'CA'
  AND (p.occupation::text ILIKE '%chiropractor%' OR p.occupation::text ILIKE '%nutrition%')
  AND NOT EXISTS (SELECT 1 FROM people.pipelines p2 WHERE p2.person_id = p.id AND p2.pipeline = 'oliabo_atlanta')
LIMIT 100;
```

## Results (Jul 20)
- 100 leads seeded to oliabo_atlanta pipeline
- 98 dietitians, 2 chiropractors (occupation field populated)
- All leads from NPI Registry API (phone-only, no emails)

## Cross-Promo Detection

When Aug 15 conflict exists (Atlanta + Fresno events), scan for out-of-state leads in target pipeline:

```sql
SELECT p.first_name, p.last_name, p.city, p.state
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) = 'GA';
```

Result: Kasey Swafford-Forrest (Clovis GA) — target for Atlanta Women's Wellness & Wealth Expo messaging.

## Report Fallback When ecosystem_central Auth Fails

```sql
INSERT INTO lead_scraper.intel (title, summary, tags, extra_data) VALUES (
  'Fresno Scout Cycle Report',
  '{lead_count} wellness leads added for Dream Big Fresno',
  ARRAY['scout-cycle', 'fresno', 'atlanta'],
  '{"agent":"hermes-atlanta","event_target":"Dream Big Fresno"}'::jsonb);
```

## Key Learnings

1. **occupation field, not sources array** — Query occupation::text ILIKE, NOT sources array (often NULL/empty)
2. **Unix socket preferred** — people_unified uses Unix socket auth (successbrian user), no password needed
3. **TCP to ecosystem_central may fail** — PGPASSFILE method for memory_writer role can fail silently with password auth