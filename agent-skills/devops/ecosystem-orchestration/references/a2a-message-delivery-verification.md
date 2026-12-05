# A2A Message Delivery Verification Reference

**Critical lesson (Aug 30, 2026):** A pre-run script claimed "Reported to meghan-alpha via A2A" — but zero messages existed in the `altair.a2a_messages` table. Script output is NOT proof of delivery. Always verify by querying the DB.

## Schema (altair.a2a_messages)

| Column | Type | Notes |
|--------|------|-------|
| id | serial / integer | Must be explicit, or the sequence must be grantable. `permission denied for sequence a2a_messages_id_seq` → use explicit `MAX(id)+1` |
| topic | varchar | **FK constraint** to `altair.a2a_topics(topic_name)`. "dealsdesk-daily-sweep" does NOT exist → use valid topic or INSERT fails |
| sender | varchar | Agent sending the message |
| target | varchar | Recipient agent ID (e.g. 'meghan-alpha') |
| subject | varchar | Message subject line |
| body | text | Full message content |
| urgency | varchar | 'critical', 'important', 'routine' |
| created_at | timestamptz | Defaults to NOW() if not specified |
| delivered_at | timestamptz | NULL until delivered |

## Valid Topics (altair.a2a_topics)

| topic_name | default_target | description |
|------------|----------------|-------------|
| intel | all | Market intelligence and pricing data |
| tasks | specific | Task assignments between agents |
| alerts | all | Critical alerts and escalations |
| fleet-status | all | Agent online/offline status |

**Never use a topic not in this table** — INSERT will fail with FK violation.

## Verified Working INSERT Pattern

```python
import psycopg2

conn = psycopg2.connect(host='100.118.53.47', user='successbrian', dbname='ecosystem_central')
cur = conn.cursor()

# Get max ID first (sequence may not be grantable)
cur.execute("SELECT COALESCE(MAX(id), 0) FROM altair.a2a_messages")
next_id = cur.fetchone()[0] + 1

body = """MESSAGE CONTENT HERE"""

cur.execute("""
    INSERT INTO altair.a2a_messages (id, topic, sender, target, subject, body, urgency, created_at, delivered_at)
    VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
    RETURNING id
""", (
    next_id,
    'intel',                          # valid topic (market intelligence)
    'altair',                         # sender
    'meghan-alpha',                   # target
    'SUBJECT LINE',
    body,
    'important'                       # urgency
))
msg_id = cur.fetchone()[0]
conn.commit()

# Verify it landed
cur.execute("SELECT id, subject, created_at FROM altair.a2a_messages WHERE id = %s", (msg_id,))
row = cur.fetchone()
print(f"A2A sent: ID={row[0]}, subject='{row[1]}', created={row[2]}")

cur.close()
conn.close()
```

## Verification Query (always run after claiming A2A sent)

```sql
SELECT id, topic, sender, target, subject, created_at, delivered_at
FROM altair.a2a_messages
WHERE target = 'meghan-alpha'
ORDER BY created_at DESC
LIMIT 5;
```

If the row you just inserted is NOT in the results → the INSERT failed silently (FK or sequence error). Re-insert with correct topic.

## Common Failure Modes

1. **FK violation on topic**: Topic not in `altair.a2a_topics` → `INSERT ... violates foreign key constraint "a2a_messages_topic_fkey"`. Fix: use 'intel', 'tasks', 'alerts', or 'fleet-status'.

2. **Sequence permission denied**: `permission denied for sequence a2a_messages_id_seq` → use explicit `MAX(id)+1` instead of DEFAULT.

3. **Wrong column name**: Use `target` NOT `receiver`, `topic` NOT `receiver` or `type`.

4. **Script output ≠ delivery**: "A2A message sent" in script output means the script tried, not that it succeeded. Always query the table.

## When to Use Which Topic

| Situation | Topic |
|-----------|-------|
| Market intel, deal flow, pricing data | `intel` |
| Task assignment to a specific agent | `tasks` |
| Critical infrastructure failure, escalation | `alerts` |
| Agent health/online status | `fleet-status` |

## Pre-run Verification Checklist

When a pre-run script claims A2A delivery:
- [ ] Query `altair.a2a_messages WHERE target = 'meghan-alpha' AND created_at > NOW() - INTERVAL '24 hours'`
- [ ] Confirm subject line matches what was claimed
- [ ] If zero rows → INSERT the report manually using the verified pattern above
