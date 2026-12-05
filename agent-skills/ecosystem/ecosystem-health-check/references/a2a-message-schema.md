# A2A Message Schema Reference

Schema for `altair.a2a_messages` — used for direct agent-to-agent escalation.

## Table Location
Database: `ecosystem_central`
Schema: `altair`
Table: `a2a_messages`

## Columns

| Column | Type | Required | Notes |
|--------|------|----------|-------|
| id | integer | auto-inc | Primary key |
| topic | varchar(100) | yes | Must exist in `a2a_topics` (FK). Valid: `alerts`, `intel`, `tasks`, `fleet-status` |
| sender | varchar(100) | yes | Sending agent name (e.g., `'altair'`) |
| target | varchar(200) | yes | Recipient agent name (e.g., `'meghan-alpha'`) |
| subject | varchar(500) | no | Short subject line |
| body | text | no | Full message body |
| urgency | varchar(20) | no | Default `'routine'`. Use `'critical'` for emergencies |
| read | boolean | no | Default false |
| read_by | text[] | no | Array of readers |
| expires_at | timestamp | no | Auto-expires |
| created_at | timestamp | yes | Default now() |
| delivered_at | timestamp | no | Delivery confirmation |

## Common Mistakes

1. **Wrong columns**: `recipient`, `message` do NOT exist. Use `target`, `body`.
2. **Invalid topic**: Any topic not in `a2a_topics` causes FK violation. Check first: `SELECT topic_name FROM a2a_topics;`
3. **Cross-DB query**: `a2a_messages` is in `ecosystem_central` under `altair` schema. Cannot query from `altair` psql session using 3-part naming. Connect directly: `psql -d ecosystem_central -c "SELECT * FROM altair.a2a_messages ..."`

## Quick Insert Template

```sql
INSERT INTO ecosystem_central.altair.a2a_messages (topic, sender, target, subject, body, urgency, created_at)
VALUES ('alerts', 'altair', 'meghan-alpha', 'Subject', 'Message body', 'critical', now());
```

## A2A Alert Files

- `~/.a2a-alert` — Flag file (non-empty = unread A2A alert present)
- `~/A2A-INBOX.md` — Actual A2A alert content (Mavity watchdog, provider health)
- **Clear after reading**: `rm -f ~/.a2a-alert ~/A2A-INBOX.md`
- **Do NOT use `echo "" >` on dotfiles** — security scan BLOCKS this in cron mode. Use `rm -f` instead.
