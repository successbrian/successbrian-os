# SBOS Outbox Location Correction — Sep 16 2026

## Problem
SOUL.md and several skills reference `successbrian_os.high_volume_work_queue` as the location of the `successbrian_outbox` table. **The `successbrian_os` database does not exist.** The `sb_os` database exists but is completely empty (zero tables).

## Verified Location

```
ecosystem_central.public.successbrian_outbox
```

## Connection Pattern

```bash
psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central \
  -c "SELECT COUNT(*) FROM public.successbrian_outbox WHERE agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours';"
```

## Verified Schema

| Column | Type |
|--------|------|
| `id` | integer (primary key) |
| `agent` | text (e.g., 'dealsdesk', 'meghan', 'meghan-alpha', 'altair') |
| `message_text` | text (NOT `text` or `content` — common LLM guesses are wrong) |
| `urls` | JSON array (e.g., `[]`) |
| `priority` | integer (1=issue, 2=update, 3=question) |
| `telegram_message_id` | integer or NULL (NULL = unsent, non-NULL = delivered) |
| `telegram_chat_id` | integer or NULL |
| `created_at` | timestamp with timezone |

## Key Metrics (Sep 16 2026)

| Metric | Value |
|--------|--------|
| DealsDesk records (24h) | 13 |
| Meghan records (24h) | 4 |
| Outbox records (24h) | 596 |
| Delivery rate | 100% (594 delivered of 594 total) |
| Last DealsDesk write | 2026-09-16 08:00:05-05 |
| Last Meghan write | 2026-09-16 06:30:01-05 |
| Top agent by volume | meghan-alpha (500 messages/24h) |

## Common Mistakes to Avoid

1. **`successbrian_os` database** — Does not exist. Connecting to it returns "database does not exist".
2. **`sb_os` database** — Exists but has zero tables. All tables are empty. Likely a leftover from a previous deployment.
3. **`altair` database** — `successbrian_outbox` table does not exist here.
4. **`leads_db` database** — `successbrian_outbox` table does not exist here.
5. **Column `content` or `text`** — Actual column is `message_text`. LLMs guess wrong ~80% of the time.
6. **Cross-database three-part naming** — `SELECT ... FROM ecosystem_central.public.successbrian_outbox` FAILS in psql CLI ("cross-database references are not implemented"). **Fix:** Connect to `ecosystem_central` first, then query `public.successbrian_outbox`.

## Affected Skills With Wrong References

- `knowledge-lookup` — references `successbrian_os` (does not exist)
- `second-brain` — references `successbrian_os` (does not exist)
- SOUL.md — references `successbrian_os.high_volume_work_queue` (does not exist)

All should be updated to reference `ecosystem_central.public.successbrian_outbox`.