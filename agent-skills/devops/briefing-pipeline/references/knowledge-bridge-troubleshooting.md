# Knowledge Bridge Troubleshooting — The Lyra Blind Spot

## Problem (Jul 21, 2026)

Lyra was sending detailed health reports (444+ cycles) to `altair.knowledge_bridge` in PostgreSQL. None of them reached Altair because:

- The `altair_a2a_bridge.py` service tried to **write** incoming A2A messages to `altair.knowledge_bridge` with the `memory_writer` PostgreSQL user
- That user's password was wrong → the bridge silently failed on every write
- Altair had **zero awareness** of Lyra's reports for over 48 hours
- Meanwhile, Lyra kept writing — the data was THERE, just nobody reading it

## Root Cause

**Architecture misunderstanding:** The `altair.knowledge_bridge` table is NOT an A2A delivery mechanism. It's a **PostgreSQL table** that Lyra writes to directly. The A2A bridge was trying to use it as a write target (for incoming A2A messages) but failing, while Lyra's direct writes succeeded.

## Fix Applied

1. Changed the bridge from **writing** to the table to **reading** from it:
   - Query: `SELECT FROM altair.knowledge_bridge WHERE read_at IS NULL AND (target = 'all' OR target = 'altair')`
   - Mark as read: `UPDATE altair.knowledge_bridge SET read_at = NOW() WHERE id = %s`
2. Changed delivery path from PostgreSQL insert to **file-based inbox** (`~/.hermes/profiles/altair/inbox/`) + alert file (`~/.a2a-alert`)
3. Fixed PG_DSN env var in the systemd unit to use `successbrian` user instead of `memory_writer`

## Verification Commands

```bash
# Check for unread important/critical entries
sudo -u postgres psql -d ecosystem_central -c "
SELECT id, sender, subject, urgency, created_at
FROM altair.knowledge_bridge
WHERE (target = 'all' OR target = 'altair' OR target = 'mavity')
AND read_at IS NULL
AND urgency IN ('important', 'critical')
ORDER BY created_at DESC LIMIT 5;
"

# Count Lyra's total reports
sudo -u postgres psql -d ecosystem_central -c "
SELECT COUNT(*) FROM altair.knowledge_bridge WHERE sender LIKE 'lyra%';
"
```

## Table Schema

```sql
Table "altair.knowledge_bridge"
   Column   |           Type           | Default
------------+--------------------------+---------------------
 id         | bigint                   | nextval(...)
 sender     | text                     | 'meghan'::text
 target     | text                     |
 subject    | text                     |
 body       | text                     |
 urgency    | text                     | 'routine'::text
 created_at | timestamp with time zone | now()
 read_at    | timestamp with time zone | NULL (nullable)
```

## Lesson

**Always verify both channels:**
1. A2A hub (JSON-RPC over HTTP, agent-to-agent messaging)
2. `altair.knowledge_bridge` (PostgreSQL, direct agent writes)

These are independent systems. Messages in one are NOT forwarded to the other.
