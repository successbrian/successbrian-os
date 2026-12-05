# :30 Analysis Session Infrastructure Findings — Aug 30, 2026

Discovered during the 20:30 CDT ecosystem analysis. Extends the infrastructure-triage SKILL.md body.

## AnythingLLM API Returns HTML Instead of JSON (Aug 30, 2026)

- **Symptom:** Service running on port 3000 (`/api/ping` returns `{"online":true}`), but ALL other API endpoints return the React SPA HTML shell (`<!DOCTYPE html>...`). `curl http://127.0.0.1:3000/api/v1/chats` → HTML.
- **Root cause:** AnythingLLM Node.js server running but API routes not matched — requests fall through to SPA catch-all handler. Ollama provider also misconfigured: `.env` has `OLLAMA_BASE_PATH=http://localhost:11434` but no service on 11434. llama-server IS on port 46317 with working OpenAI-compatible `/v1/chat/completions` endpoint.
- **Quick probe:** `curl -s -m 5 http://127.0.0.1:3000/api/v1/health | head -c 50` — if starts with `<!DOCTYPE`, API is broken.
- **Fix path:** Switch to `litellm` provider:
  - Edit `/home/successbrian/anything-llm/server/.env`
  - Add: `LLM_PROVIDER=litellm`
  - Add: `LITE_LLM_BASE_PATH=http://127.0.0.1:46317/v1`
  - Add: `LITE_LLM_MODEL_PREF=gemma-3-4b-it`
  - Then: `sudo systemctl restart anythingllm`
- **Impact:** Meghan-alpha memory writes fail — "No prior Meghan Alpha records" in every cycle. KiloCode decisions still flow but context lost each cycle.
- **Env file location:** `/home/successbrian/anything-llm/server/.env` (service runs from `server/` dir)

## DealsDesk Dual-Outbox Routing (Aug 30, 2026)

- DealsDesk writes to TWO outbox tables:
  - `ecosystem_central.successbrian_os.outbox` — DealsDesk's own Telegram bot path (48/54 delivered today)
  - `ecosystem_central.public.successbrian_outbox` — consumed by `successbrian-svc` daemon via Redis queue; 0 entries from DealsDesk today
- `successbrian-svc` reads from Redis `successbrian:outbox`, NOT directly from `public.successbrian_outbox`
- `pg_to_redis_outbox_bridge.py` moves `public.successbrian_outbox` → Redis → successbrian-svc → Telegram
- Key column differences:
  - `successbrian_os.outbox`: `source_agent, subject, body, priority, delivered_at`
  - `public.successbrian_outbox`: `agent, message_text, urls, priority, telegram_message_id`

## DealsDesk Typo-Sniper ImportError (Aug 30, 2026)

- Scripts failing with: `ImportError: cannot import name 'is_blocked' from 'scripts.typo_sniper_retry_loop'`
- Root cause: script runs from `/tmp` but imports from `/home/dealsdesk/scripts/` — PYTHONPATH doesn't include the dealdesk scripts dir
- Fix: set `PYTHONPATH=/home/dealsdesk/scripts` before running, or run from the dealdesk home dir

## Redis Queue Flow (Aug 30, 2026 — Confirmed)

- `successbrian:outbox` in Redis = the live delivery queue consumed by `successbrian-svc` daemon
- `successbrian-svc` (PID 46429) polls Redis queue, delivers to Telegram, marks `telegram_message_id` on the PostgreSQL row
- Meghan-alpha pushes to Redis directly (priority 2 messages) and to `public.successbrian_outbox` (via bridge)
- Altair's messages pushed directly to Redis by this analysis script
- Queue depth check: `redis-cli -a 'RedisA2A2026SecurePass' llen successbrian:outbox`
- Delivery rate: ~1 message per second; 15 messages clear in ~15 seconds

## :30 Analysis SQL Patterns (Aug 30, 2026)

- `ORDER BY` cannot reference SELECT-list alias in this PostgreSQL version: `ORDER BY cnt DESC` fails with `column "cnt" does not exist`. Use `ORDER BY COUNT(*) DESC` or wrap in subquery.
- `successbrian_outbox` lives in `ecosystem_central.public`, NOT `leads_db` (which returned "relation does not exist")
- `public.successbrian_outbox` columns: `id, agent, message_text, urls, priority, telegram_message_id, telegram_chat_id, created_at` (no `sent_at`, no `status`)
- Delivery confirmed: `telegram_message_id IS NOT NULL`
- Also confirmed: `successbrian_os.outbox` is a DIFFERENT table with different schema (`source_agent, subject, body, priority, delivered_at`)
