# SBOS Outbox Schema Discovery (Aug 30, 2026)

## The Problem

Assumed `leads_db.successbrian_outbox` with columns `text` and `sent_at`. None of that was correct.

## What Actually Exists

```sql
-- Database: ecosystem_central  (NOT leads_db)
-- Schema:   public
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'successbrian_outbox'
ORDER BY ordinal_position;
```

| column | type | notes |
|--------|------|-------|
| id | bigint | PK |
| agent | text | e.g. 'meghan-alpha', 'dealsdesk', 'altair' |
| message_text | text | **NOT** `text` — the message body |
| urls | text | array-like string |
| priority | integer | 1=issue, 2=update, 3=question |
| telegram_message_id | bigint | **NOT** `sent_at` — if set (not null), the message was delivered to Telegram |
| telegram_chat_id | bigint | Telegram chat ID |
| created_at | timestamptz | when the message was written to the outbox |

## What Went Wrong

1. **Wrong database**: Connected to `leads_db` first → `\dt` returned only `test_emails` and `test_people`. The real `successbrian_outbox` table lives in `ecosystem_central`.
2. **Wrong column names**: Tried `SELECT ... text, sent_at` → `column 'sent_at' does not exist` and `column 'text' does not exist`. The actual columns are `message_text` and `telegram_message_id`.
3. **Assumed `sent_at` timestamp**: The outbox has no timestamp column for when a message was sent. Delivery status is inferred from `telegram_message_id IS NOT NULL`.

## The Fix

```sql
-- Correct queries for the SBOS outbox:
-- Count messages in last 24h:
SELECT COUNT(*) FROM successbrian_outbox
WHERE agent = 'dealsdesk'
AND created_at >= NOW() - INTERVAL '24h';

-- Check sent status (telegram_message_id set = delivered):
SELECT COUNT(*) FROM successbrian_outbox
WHERE telegram_message_id IS NOT NULL
AND created_at >= NOW() - INTERVAL '2h';

-- Unsent messages (backlog):
SELECT COUNT(*) FROM successbrian_outbox
WHERE telegram_message_id IS NULL
AND created_at >= NOW() - INTERVAL '2h';
```

## Key Lesson

The `successbrian_outbox` table lives in `ecosystem_central.public`, not `leads_db`. Column names that "sound right" (`text`, `sent_at`) are wrong — always verify with `information_schema.columns` before writing queries. The `telegram_message_id` column doubles as the sent-status flag (null = unsent, set = delivered via successbrian-svc daemon).

## Reference Case

- **Date:** Aug 30, 2026
- **Database:** `ecosystem_central` (discovered after `leads_db` returned empty)
- **Table:** `public.successbrian_outbox` (discovered after `ecosystem_central` was confirmed)
- **Wrong assumptions:** column `text` → actual `message_text`; column `sent_at` → actual `telegram_message_id`
- **Discovery query that saved the session:** `SELECT column_name FROM information_schema.columns WHERE table_name='successbrian_outbox'`
