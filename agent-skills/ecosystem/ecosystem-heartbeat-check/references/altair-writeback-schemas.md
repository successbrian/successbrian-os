# Altair Write-back Table Schemas (verified 2026-09-20)

## ecosystem_central.public

### successbrian_outbox
Columns: id (bigint), agent (text), message_text (text), urls (text), priority (int), telegram_message_id (bigint), telegram_chat_id (bigint), created_at (timestamptz)
- **Delivery check**: `telegram_message_id IS NOT NULL` indicates successful delivery.
- **Verification**: `SELECT id, agent, priority, telegram_message_id FROM successbrian_outbox ORDER BY id DESC LIMIT 5;`

### marketplace_listings
Columns: id, source, source_id, title, price, url, status, last_seen, created_at, updated_at
- Timestamp column is `created_at` (NOT `scraped_at` — that caused 3 consecutive query failures).
- **eBay finds (last 24h)**: `SELECT COUNT(*) FROM marketplace_listings WHERE source='ebay' AND created_at >= NOW() - INTERVAL '24 hours';`
- **Last DB write**: `SELECT MAX(created_at) FROM marketplace_listings;`

## altair.public

### second_brain
Columns: id (int), topic (varchar), category (varchar), content (text), confidence (varchar), source (text), verification (text), confirmed_at (timestamptz), expires_at (timestamptz)
- Write-back pattern: `INSERT INTO public.second_brain (topic, content, confidence, source, verification, tags, confirmed_at, expires_at) VALUES (...)`

### knowledge_bridge
Columns: id (int), target (text), source (text), message (text), created_at (timestamptz)
- Target can be broad (e.g., 'all') for broadcast messages.

### agent_dreams
Columns: id (int), agent (text), category (text), training_topic (int), title (text), content (text), key_findings (jsonb), metadata (jsonb), created_at (timestamptz)
- `training_topic` is INTEGER, not TEXT.
- `key_findings` and `metadata` are JSONB arrays/objects.

## Quick Reference

| Table | Key Columns | Notes |
|--------|-------------|--------|
| successbrian_outbox | id, agent, message_text, telegram_message_id, telegram_chat_id, created_at | delivery: telegram_message_id IS NOT NULL |
| marketplace_listings | source, created_at, last_seen, status | source='ebay', timestamp=created_at |
| second_brain | topic, content, confidence, source | INSERT topic/content/confidence/source/verification/tags |
| knowledge_bridge | target, source, message, created_at | target='all' for broadcast |
| agent_dreams | agent, training_topic (int), key_findings (jsonb) | training_topic must be integer |

## Common Pitfalls
- **Cross-DB queries**: `ecosystem_central.public.successbrian_outbox` cannot be queried from `altair` psql. Always connect directly: `psql -h /var/run/postgresql -U successbrian -d ecosystem_central`.
- **Column name traps**: `marketplace_listings` has `created_at` (not `scraped_at`); `second_brain` has `confirmed_at` (not `confirmed_at` typo in error message).
- **JSONB handling**: `key_findings`/`metadata` are JSONB — use `->` or `>>` for access.
- **Timestamp precision**: All timestamps are `timestamptz`; compare with `NOW()` or `INTERVAL` directly.