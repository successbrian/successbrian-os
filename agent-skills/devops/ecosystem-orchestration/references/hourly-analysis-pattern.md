# Hourly Ecosystem Analysis Pattern

## Overview
Brian wants hourly analysis messages at :30 past each hour, delivered via Redis queue to Telegram. Format: issues found, fixes applied, what's working well/poorly, and 1-2 questions (one at a time).

## Delivery Mechanism
- **Cron job:** `altair-hourly-analysis` at `30 * * * *`
- **Queue:** Push to `successbrian:outbox` with `{"from":"altair","text":"...","priority":1,"urls":[]}`
- **Push method — both work:**
  - **redis-cli (system Python):** `redis-cli -a RedisA2A2026SecurePass --no-auth-warning LPUSH successbrian:outbox '{"from":"altair","text":"...","priority":2,"urls":[]}'` — single-quote JSON, keep `text` free of single quotes.
  - **Python redis module (verified 2026-08-27):** `python3 -c "import redis, json; r=redis.Redis(host='127.0.0.1', password='RedisA2A2026SecurePass', decode_responses=True); r.lpush('successbrian:outbox', json.dumps({'from':'altair','text':'...','priority':3,'urls':[]}))"` — works in cron context. **Use Python when text contains single quotes/apostrophes.**
- **Push each QUESTION as its own priority=3 message** — one at a time so Brian can reply individually. Confirm with `LLEN successbrian:outbox`; successbrian-svc drains to Telegram within seconds/minutes (queue returns to 0).
- **Telegram delivery:** `successbrian-svc` daemon picks up, sends to chat 1116052367, records message_id in PostgreSQL

## DB Location Map (verified 2026-08-24)

The cron prompt says "query `leads_db.successbrian_outbox`" — **WRONG**. `leads_db` only has a `summit` schema (no outbox table). Real locations:

- **Outbox queue table:** `ecosystem_central.public.successbrian_outbox` — columns `id, agent, message_text, urls, priority (default 2), telegram_message_id, telegram_chat_id, created_at`. There is **no `sent_at` column** — delivery is indicated by `telegram_message_id IS NOT NULL`. Sibling tables: `successbrian_os.outbox`, `successbrian_os.agent_outbox`, `dealsdesk.email_outbox`.
- **successbrian-svc is now a SYSTEM unit** (verified 2026-08-26): `/etc/systemd/system/successbrian-svc.service`, so plain `systemctl status successbrian-svc` works directly (no `--user` needed; the old "user unit" note is stale). Process = `/home/successbrian/.local/bin/successbrian-svc`. **Orphan-detection gotcha:** if `ps aux | grep successbrian-svc` shows more than one process, check which PID systemd actually owns via `cat /sys/fs/cgroup/system.slice/successbrian-svc.service/cgroup.procs` (or `systemctl show successbrian-svc -p MainPID`). Any extra process NOT in the cgroup is an orphan duplicate competing for the Telegram `getUpdates` lock — kill the orphan (never the Main PID). Killing the orphan does NOT clear an active 409 (stale-session cause persists; see `telegram-409-approach` skill).
- **Meghan:** unit `meghan-alpha-kilocode.service` (user), process `/usr/bin/python3 /root/meghan_alpha_kilocode.py` (runs as root from /root). She writes output to `intel_buffer`, NOT directly to `successbrian_outbox` — **0 outbox messages ≠ broken**. Fastest health check: `cat /var/lib/meghan-alpha/state.json` → `{"cycle": N, "last_memory_write": <epoch>, "consecutive_errors": N}` (cycle advancing + 0 errors = healthy). Fallback: `journalctl -u meghan-alpha-kilocode.service` for cycle # / "0 intel items pending".
  - **SILENT GAP DETECTED (Aug 27, 2026):** Meghan had 0 outbox messages for 5 days (last Aug 22) despite 2 systemd services running (`meghan-alpha.service` + `meghan-alpha-kilocode.service`). She may write to A2A hub or intel_buffer instead. Check `intel_buffer` for `source LIKE '%meghan%'` and A2A hub for `meghan-alpha` agent heartbeats. If both silent + state.json stalled → investigate/restart.
- **DeepSeek balance (fleet-wide dependency):** `curl -s https://api.deepseek.com/user/balance -H "Authorization: Bearer $DEEPSEEK_API_KEY"` → `{"is_available":true,"balance_infos":[{"currency":"USD","total_balance":"..."}]}`. Key in `/home/successbrian/.hermes/profiles/altair/.env` (`DEEPSEEK_API_KEY=`). Thin balance cascades into MSV enrichment throughput collapse, dealsdesk rate-limit loops, and 402 blackouts across the fleet — watch the burn rate across hours.
- **DealsDesk ACTIVE ingestion store:** `ecosystem_central.public.marketplace_listings` (keyed by `scraped_via`) — the LIVE table. Per-source last-24h: `SELECT scraped_via, count(*), max(created_at) FROM public.marketplace_listings WHERE created_at > now() - interval '24 hours' GROUP BY 1;`. `scraped_via='deal_hunter'` is the eBay-specific scraper source (0 recent rows = eBay hunter stalled). Grading step lives in `public.deal_evaluations` — PK is integer `listing_id` (NOT uuid, NOT linked to deal_pipeline), timestamp col is `evaluated_at` (there is NO `created_at`); 0 recent rows = eval dead.
- **DealsDesk LEGACY/older store:** `ecosystem_central.public.deal_pipeline` (`deal_id uuid, source_platform, status, tier, dids_score, created_at`) — mostly craigslist (6805) + jawa.gg, largely stale for eBay (as of 2026-08-25 last eBay write Aug 23); do NOT judge DealsDesk health by it alone. `raw_listings` is stale legacy (last Aug 13). Others: `seen_listings`, `flip_listings`, `sales_listings`, `benchmark_listings`.
- **TWO different `deal_pipeline` tables — do not conflate.** `dealsdesk.deal_pipeline` is a **CRM/sales pipeline** (columns `name, contact_id, amount bigint, currency, stage [default 'new'], probability, expected_close_date, actual_close_date, pipeline_category, linked_build_id, linked_flip_id, won_reason, lost_reason, created_at, updated_at`) — this is deal-stage tracking, NOT the listing-ingestion store. It is unrelated to `public.deal_pipeline` (the `deal_id uuid / source_platform / status / tier / dids_score` listing store). "0 new pipeline deals" means different things depending on which table you query — always state which one.
- **`marketplace_listings` has BOTH `source` AND `scraped_via` columns.** `source` = marketplace name (values observed: `jawa.gg`, `ebay`, `craigslist`, `ebay_typo_sniper`, and a case-variant `eBay`); `scraped_via` = scraper identity (e.g. `deal_hunter`). **Case-sensitivity gotcha:** `source` contains both `ebay` and `eBay` as separate values — group with `lower(source)` or `source ILIKE 'ebay%'` to get a true eBay total (else counts split and look low).
- **DealsDesk agent service:** `dealsdesk-agent.service` (SYSTEM unit, `/usr/bin/python3 /home/dealsdesk/dealsdesk_agent.py`). `journalctl --user` shows NO entries for it — it is NOT a user unit. A "Rate limited — will retry next cycle" log loop = LLM provider throttling (usually thin DeepSeek balance), not eBay rate-limiting. Helper: `/home/dealsdesk/scripts/check_dealhunter.py` reports `marketplace_listings WHERE scraped_via='deal_hunter'` in the last hour.
- **AnythingLLM:** runs from `/home/successbrian/anything-llm/server` (`node index.js`); system `anythingllm.service` is disabled/dead (won't survive reboot). `/api/ping` → `{"online":true}`.
- **AnythingLLM working API key (verified 2026-08-26 16:45 CDT):** `brx-c2d3ce88f2dac706a6917388ca067dc5-4cba9ea17d3efe87084fa53b` — confirmed against `/api/v1/workspaces` (returns 15 workspaces including DealsDesk id:7). **Do NOT use `sk-39c2d2f...` from memory** — that key is invalid/expired (returns 403 "No valid api key found"). The current key is in the AnythingLLM UI/API but is NOT auto-discoverable via `.env` (the data dir only contains `lancedb/`). When the API returns 403, always re-verify with this exact bearer and curl `http://localhost:3001/api/v1/workspaces` — if it returns the JSON array, the key works.
- **Ollama runaway + auto-respawn (Aug 26, 2026 — distinct from "model stuck in Stopping" pattern):** 2+ `llama-server` processes consuming 700%+ CPU combined → `kill -9 <pid>` as `successbrian` returns "Operation not permitted" (Ollama runs as `ollama` user). `sudo kill -9` works BUT the parent `ollama` service respawns a fresh `llama-server` immediately (each new request triggers a model load). The single-process kill is a whack-a-mole. The correct fix is `sudo systemctl stop ollama` (NOT just `restart` — restart immediately re-loads models on the next request). Verify with `ps aux | grep llama-server` → 0 processes, and `uptime` load should drop within minutes. Note: stopping Ollama will break any agent actively making local inference calls — coordinate with cron schedule or accept temporary local-LLM downtime.
- **Ollama service completely stopped (Aug 27, 2026):** `systemctl is-active ollama` returns "inactive" (dead), no processes running. AnythingLLM fails with "Your Ollama instance could not be reached or is not responding." Fix: `sudo systemctl start ollama`. Verify: `systemctl is-active ollama` returns "active" AND AnythingLLM `/api/ping` returns `{"online":true}`. This is a DIFFERENT failure mode from auto-respawn — service died silently, not runaway CPU. See `ollama-service-management/references/ollama-service-stopped.md`.

Key queries:
```
-- DealsDesk finds last 24h (ACTIVE store)
SELECT count(*) FROM ecosystem_central.public.marketplace_listings WHERE created_at > now() - interval '24 hours';
-- DealsDesk eval freshness (0 rows = grading dead)
SELECT count(*), max(evaluated_at) FROM ecosystem_central.public.deal_evaluations WHERE evaluated_at > now() - interval '24 hours';
-- delivery last hour
SELECT count(*) FROM ecosystem_central.public.successbrian_outbox WHERE telegram_message_id IS NOT NULL AND created_at > now() - interval '1 hour';
-- 7-day find trend
SELECT date_trunc('day', created_at)::date d, count(*) FROM ecosystem_central.public.deal_pipeline WHERE created_at > now() - interval '7 days' GROUP BY 1 ORDER BY 1;
```

## Message Structure
```
[ISSUE] Brief description
[FIX] What was applied
[WORKING] What's good
[QUESTION] Single, answerable question
```

## Questions Must Be:
- Answerable with a single reply
- Sent as SEPARATE messages (one at a time)
- About things you're <80% sure on

## Fixes Reported Next Hour
Fixes applied today are reported in the next hour's analysis, not immediately.

## Implementation Steps
1. Create cron job that runs at :30 past each hour
2. Agent runs ecosystem analysis (check agents, DB, Redis, services)
3. Push messages to `successbrian:outbox` Redis list
4. `successbrian-svc` delivers to Telegram
5. Reply routing: Brian replies → daemon looks up original message in PG → routes to agent's inbox

## Example Output
```
Issues: DealsDesk PostgreSQL connection timing out
Fixes: Added TCP connection with retry logic
Working: Redis queue delivery 100%
Questions: Should we increase DB connection pool from 10 to 20?
```

## Agent Configuration
Each agent should:
1. Push to `successbrian:outbox` when they have output
2. Poll `successbrian:inbox:<agent-name>` for replies
3. Process replies as directives from Brian