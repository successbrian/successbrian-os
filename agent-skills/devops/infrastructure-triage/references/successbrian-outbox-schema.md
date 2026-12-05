# successbrian_outbox Schema Reference

**Table**: `ecosystem_central.public.successbrian_outbox`

**Columns** (verified Aug 28 2026):
| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK, sequence `successbrian_outbox_id_seq` |
| agent | text | Source agent name (e.g., 'meghan-alpha', 'dealsdesk', 'lyra') |
| message_text | text | Full message content |
| urls | text | JSON array string (default '{}') |
| priority | integer | Default 2 (1=issue, 2=update, 3=question) |
| telegram_message_id | bigint | Populated by successbrian-svc after delivery |
| telegram_chat_id | bigint | Target chat (Brian: 1116052367) |
| created_at | timestamp with time zone | **NOT `sent_at`** — default `now()` |

**Critical**: The column is `created_at`, NOT `sent_at`. Multiple queries in this session failed using `sent_at`.

**Query patterns**:
```sql
-- Last 24h by agent
SELECT agent, count(*), max(created_at) 
FROM public.successbrian_outbox 
WHERE created_at >= NOW() - INTERVAL '24 hours' 
GROUP BY agent;

-- Undelivered (no telegram_message_id)
SELECT * FROM public.successbrian_outbox 
WHERE telegram_message_id IS NULL 
ORDER BY created_at DESC;

-- Meghan-specific (after bridge fix)
SELECT count(*) FROM public.successbrian_outbox 
WHERE agent='meghan-alpha' AND created_at >= NOW() - INTERVAL '1 hour';
```

**Delivery flow**:
1. Agent/bridge inserts row → `created_at` = now(), `telegram_message_id` = NULL
2. `successbrian-svc` (systemd) polls Redis `successbrian:outbox` list
3. Sends to Telegram → gets `message_id` from API
4. Updates row: `telegram_message_id` = returned ID
5. Row now marked "delivered"