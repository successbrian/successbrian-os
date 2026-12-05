# Campaign Quick Reference — June/July 2026

## Event Calendar

| Date | Day | City | Pipeline | Special |
|------|-----|------|----------|---------|
| Jun 24 | Wed | Chicago | `oliabo_chicago` | Joe Morton COO, giveaways |
| Jun 25 | Thu | Edina | `oliabo_edina` | Regular EVOO + Flex |
| Jun 26 | Fri | Brentwood TN | `oliabo_nashville` | Joe Morton COO, giveaways |
| Jun 27 | Sat | Roswell GA (10am) | `oliabo_atlanta` | Joe Morton COO, giveaways |
| Jul 9 | Thu | Edina SPECIAL | `oliabo_edina` | Joe Morton, 6pm meet & greet |
| Jul 23 | Thu | Edina | `oliabo_edina` | Regular |
| Every Tue | — | Zoom | `oliabo_zoom` | Dr. Jerry Zoom call |

## Task Queue Status (as of June 12)

| Pipeline | Tasks | Status |
|----------|-------|--------|
| oliabo_edina (Jun 25) | 885 | Priority: 10→9→8→7→6→5 |
| oliabo_chicago (Jun 24) | 248 | Near 250 target |
| oliabo_nashville (Jun 26) | 250 | Ready |
| oliabo_atlanta (Jun 27) | 250 | Ready |
| oliabo_edina (Jul 9 VIP) | 66 | Score 70+ only |
| oliabo_zoom (weekly) | 5,000 | Non-local prospects |

## SQL: Check Available Sends (before committing to 250/day)

```sql
-- Edina area, scored ≥ 40, never sent to
SELECT COUNT(*) FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.state = 'MN'
  AND (p.city ILIKE ANY(ARRAY['edina%','minneapolis%','bloomington%','richfield%']))
  AND p.lead_score >= 40
  AND NOT EXISTS (
    SELECT 1 FROM people.email_tracking et 
    WHERE et.person_id = p.id AND et.event_type = 'sent'
  );
```

## SQL: Send the Top 250

```sql
SELECT p.id, p.first_name, p.last_name, p.lead_score, e.email
FROM people.tasks t
JOIN people.people p ON p.id = t.person_id
JOIN people.emails e ON e.person_id = p.id
WHERE t.task_type = 'send_invite'
  AND t.event_date = '2026-06-25'
  AND t.status = 'pending'
ORDER BY t.priority DESC, p.lead_score DESC
LIMIT 250;
```

## Email Template: National Movement Framing

Every invite should mention:
1. The specific event they're invited to
2. EVOO tasting + Flex sampling (every in-person event)
3. Upcoming Joe Morton special (July 9 Edina, or their city's event)
4. Chicago/Nashville/Atlanta events coming
5. Weekly Dr. Jerry Zoom call (low barrier entry)

This gives people multiple reasons to engage even if they can't make the immediate date.
