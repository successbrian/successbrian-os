# Campaign SQL Quick Reference

## Per-City Task Creation

Create 250 invitation tasks for a city campaign:
```sql
INSERT INTO people.tasks (person_id, task_type, event_date, status, priority, due_date, notes)
SELECT p.id, 'send_invite', '{date}', 'pending',
       CASE WHEN p.lead_score >= 80 THEN 9 WHEN p.lead_score >= 60 THEN 7 ELSE 5 END,
       '{date}'::date - INTERVAL '2 days',
       '{pipeline} event - {notes}'
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.state = '{state}'
  AND (p.city ILIKE ANY(ARRAY[{city_patterns}]))
  AND p.lead_score >= 40
  AND NOT EXISTS (SELECT 1 FROM people.email_tracking et WHERE et.person_id = p.id AND et.event_type = 'sent')
  AND NOT EXISTS (SELECT 1 FROM people.tasks t WHERE t.person_id = p.id AND t.task_type = 'send_invite' AND t.event_date = '{date}')
ORDER BY p.lead_score DESC
LIMIT 250;
```

## Count Edina-Area Prospects with Emails

```sql
SELECT COUNT(*) FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.state = 'MN'
  AND (p.city ILIKE ANY(ARRAY['edina%','minneapolis%','bloomington%','richfield%',
       'plymouth%','hopkins%','minnetonka%','st. louis%','golden valley%',
       'eden prairie%','burnsville%','eagan%','saint paul%','st. paul%',
       'roseville%','maple grove%','brooklyn park%','woodbury%']))
  AND p.lead_score >= 40
  AND NOT EXISTS (SELECT 1 FROM people.email_tracking et WHERE et.person_id = p.id AND et.event_type = 'sent');
```

## Exclude Already-Invited

```sql
WHERE NOT EXISTS (
  SELECT 1 FROM people.email_tracking et
  WHERE et.person_id = p.id AND et.event_type = 'sent'
);
```

## Exclude June 11 Specific Invitees

```sql
WHERE NOT EXISTS (
  SELECT 1 FROM people.email_tracking et
  WHERE et.person_id = p.id AND et.event_type = 'sent'
    AND et.event_date = '2026-06-11'
);
```

## Pipeline Entry Backfill

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, date_entered, lead_score)
SELECT DISTINCT p.id, '{pipeline}', 'suspect', CURRENT_DATE, p.lead_score
FROM people.people p
JOIN people.tasks t ON t.person_id = p.id
WHERE t.task_type = 'send_invite' AND t.event_date = '{date}'
  AND NOT EXISTS (SELECT 1 FROM people.pipelines pi WHERE pi.person_id = p.id AND pi.pipeline = '{pipeline}')
ON CONFLICT DO NOTHING;
```

## Tracking URL Construction

```python
mmdd = event_date.replace('-', '')[2:6]  # '2026-06-25' → '0625'
tracker_url = f"http://successbrianvps.com:7777/{city}?open={mmdd}{email_id}"
```

## Event Query for Dynamic Email Templates

```sql
SELECT event_date, event_name, special_notes
FROM people.events
WHERE pipeline = '{pipeline}' AND event_date >= CURRENT_DATE AND is_active = TRUE
ORDER BY event_date LIMIT 5;
```
