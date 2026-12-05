# GA Cross-Promo Opportunity - Verified Jul 19, 2026

## Atlanta Scout Status
- `oliabo-atlanta`: OFFLINE on hub (last heartbeat: 1784478347)
- Pipeline leads: 0
- Role: atlanta-scout

## GA Lead in Fresno Pipeline
**Kasey Swafford-Forrest**
- Occupation: Registered Nurse
- Location: Clovis, GA (note: Clovis exists in both CA and GA)
- Status: In `oliabo_fresno` pipeline

## August 15, 2026 Event Conflict

| Event | City | State | Speaker |
|-------|------|-------|---------|
| Dream Big Fresno | Fresno | CA | Joe Morton (COO) confirmed |
| Women's Wellness & Wealth Expo & Retreat | Atlanta | GA | No speakers listed |

## Cross-Promo Messaging Angle
```
Why travel to Atlanta for the Women's Wellness event when you can meet 
Joe Morton (COO) in Fresno on the same day? Dream Big Fresno offers 
the same wellness focus with confirmed executive-level speaker access.
```

## SQL Query
```sql
-- GA leads in Fresno pipeline
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA';
```

## Recommendation
Route GA lead to Atlanta pipeline or tag for cross-promo outreach. Atlanta scout needs re-activation or lead handoff from Fresno. The confirmed speaker (Joe Morton, COO) is a competitive advantage for GA prospects considering both events.