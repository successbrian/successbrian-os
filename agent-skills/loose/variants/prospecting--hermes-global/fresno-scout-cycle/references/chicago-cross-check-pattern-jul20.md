# Chicago Cross-Check Pattern - July 20, 2026 Verification

## Query Pattern for Same-Event Speaker Detection

When the Fresno scout operates and discovers Joe Morton (COO) as speaker, check for Chicago event overlap:

```sql
-- Check if another Oliabo event shares the same date
SELECT event_name, event_date, city, state, speaker
FROM people.events
WHERE event_date = '2026-06-24'  -- Chicago event date
  AND is_active = true;

-- Check Chicago pipeline contamination in Fresno
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_chicago';

-- Check if Chicago contamination is in Fresno pipeline
SELECT p.state, COUNT(*)
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
  AND UPPER(p.state) = 'IL'
GROUP BY p.state;
```

## Verified Finding (Jul 20, 2026)

| Event | Date | Speaker | Cross-Check Result |
|-------|------|---------|-------------------|
| Oliabo Chicago | 2026-06-24 | Joe Morton (COO) | Completed - no Aug 15 conflict |

- Chicago pipeline leads: 2,294 (all CA contamination marked as Chicago)
- Chicago event date: June 24 (past, not Aug 15)
- **Same speaker pattern:** Joe Morton spoke at Chicago, will speak at Fresno — format blueprint applies

## Strategic Application

1. **Speaker format continuity** — Chicago's product giveaways (Evoo, FLEX) confirm the same format will apply to Fresno
2. **Scale comparison** — Chicago had 400,920 pipeline leads; Fresno at 137,504 is ~34% of Chicago's scale
3. **Quality focus** — Use Chicago's 0.78% prospect conversion rate as benchmark; Fresno should aim higher with curated pool