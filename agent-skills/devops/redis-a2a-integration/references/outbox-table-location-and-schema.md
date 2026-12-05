# Outbox Table Location & Schema (verified Aug 24 2026)

The SKILL.md body has an outdated pointer: it says the reply-routing table is
`leads_db.public.successbrian_outbox`. **The table actually lives in
`ecosystem_central.public.successbrian_outbox`.** `leads_db` only contains
`summit.*` tables.

## How to find the real outbox (don't trust the task prompt either)

The recurring ":30 analysis" cron prompt says "query `leads_db.successbrian_outbox`"
— that is ALSO stale. The correct probe:

```bash
psql -U postgres -d ecosystem_central -tAc \
  "SELECT column_name, data_type FROM information_schema.columns
   WHERE table_schema='public' AND table_name='successbrian_outbox' ORDER BY ordinal_position;"
```

## Verified schema (column name → type)

| column | type |
|---|---|
| id | bigint |
| agent | text |
| message_text | text |
| urls | text (JSON array serialized as string, NOT `text[]`) |
| priority | integer |
| telegram_message_id | bigint (set once delivered to Telegram) |
| telegram_chat_id | bigint (NOT text) |
| created_at | timestamptz |

There is **no `sent_at` and no `reply_routed` column** — the SKILL.md schema
listing those is stale. Delivery is confirmed by `telegram_message_id IS NOT NULL`.

## Sibling queues in ecosystem_central

- `successbrian_os.outbox` — (source_agent, target_agent, subject, body, priority,
  delivered_at, created_at) cross-node agent→agent queue. `delivered_at` is often
  NULL on fresh rows.
- `successbrian_os.agent_outbox` — (sender, recipient, msg_type, subject, body,
  payload jsonb, priority, status, created_at).

## Delivery daemon

The active queue→Telegram→PG bridge observed Aug 24 2026 is
`pg-outbox-bridge.service` (`/home/successbrian/scripts/pg_outbox_bridge.py`,
uptime 5 days). It drains `successbrian:outbox` (Redis) and records rows into
`ecosystem_central.public.successbrian_outbox` with `telegram_message_id` set
within seconds. The older `successbrian-svc` binary (`~/.local/bin/successbrian-svc`)
referenced in SKILL.md may have been superseded — confirm via
`systemctl list-units | grep -i outbox` before assuming which daemon is live.

## End-to-end verification pattern

After pushing to `successbrian:outbox`, the queue drains within ~90s (the consumer
pops it). So a readback that shows `LLEN successbrian:outbox == 0` is the SUCCESS
condition — the authoritative confirmation is rows in
`ecosystem_central.public.successbrian_outbox` with `telegram_message_id` set, not
the Redis queue length.
