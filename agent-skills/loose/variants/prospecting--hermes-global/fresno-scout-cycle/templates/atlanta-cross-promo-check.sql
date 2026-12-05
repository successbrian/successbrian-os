# Atlanta Cross-Promo Verification Template

## Event Conflict Check

```sql
-- Check for same-day Aug 15 events
SELECT event_name, event_date, city, state, venue 
FROM people.events 
WHERE event_date = '2026-08-15';
```

## Scout Pipeline Verification

```sql
-- Target scout pipeline total
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '[target_scout]';

-- Target state leads in scout pipeline
SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = '[target_scout]' AND UPPER(p.state) = '[target_state]';

-- Contamination check
SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = '[target_scout]' AND UPPER(p.state) = 'CA';
```

## Ecosystem Central Wellness/MLM Query

```sql
-- Total wellness/MLM in target state
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = '[target_state]'
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
     OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');

-- With valid emails (CRITICAL: exclude email_needed placeholders)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = '[target_state]' AND email IS NOT NULL AND email != '' AND email != 'email_needed'
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
     OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
```

## Viability Decision Matrix

| Condition | Requirement | Atlanta (Jul 21) Result |
|-----------|-------------|------------------------|
| GA leads in Atlanta pipeline | ≥10 | FAIL (0) |
| CA contamination | <10% | FAIL (100%) |
| Same-day competitor | None | FAIL (Women's Wellness event) |
| Email coverage | ≥50% | FAIL (17%) |
| **Cross-promo viable** | All pass | **BLOCKED** |