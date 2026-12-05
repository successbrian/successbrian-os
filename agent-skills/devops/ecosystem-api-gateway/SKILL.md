---
name: ecosystem-api-gateway
description: "Use when adding external APIs via Vera's queue gateway."
version: 1.0.0
author: Altair
metadata:
  hermes:
    tags: [api, vera, gateway, queue, quota, gemini]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem API Gateway — Vera Pattern

Vera is the single point of contact for external API calls. Agents NEVER hit APIs directly. They submit to a queue table. Vera's cron cycle processes the queue, handles rate limits, tracks quota, and notifies the requesting agent via knowledge_bridge.

## Why Single-Gateway

- **Rate limit coherence** — one worker controls pacing, no agent-on-agent contention
- **Quota visibility** — one table tracks monthly usage across the fleet
- **Agent simplicity** — agents just INSERT a row, never deal with auth/retries/throttling
- **Extensible** — add new APIs by adding a table + worker function, same pattern

## Architecture

```
Agent → queue (INSERT) → Vera cron (every 2-3m) → API → result stored → knowledge_bridge notify
```

## Adding a New API

### 1. Create queue table
```sql
CREATE TABLE public.<api>_queue (
    id SERIAL PRIMARY KEY,
    requesting_agent TEXT NOT NULL,
    prompt TEXT NOT NULL,
    priority INT DEFAULT 5 CHECK (priority BETWEEN 1 AND 10),
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending','processing','done','failed')),
    result_text TEXT,
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    processed_at TIMESTAMPTZ
);
CREATE INDEX idx_<api>_queue_status ON public.<api>_queue(status, priority);
```

### 2. Create quota tracking
```sql
CREATE TABLE public.<api>_quota_state (
    quota_type TEXT NOT NULL,
    monthly_limit INT NOT NULL,
    used_this_month INT DEFAULT 0,
    next_reset_at TIMESTAMPTZ
);
```

### 3. Worker script pattern
Follow `~/scripts/vera_gemini_worker.py`:
- `load_key()` from `/vibecoder/.env`
- `process_batch(max, delay)` — pull pending, call API, store, notify
- Stop on 429 — don't retry, next tick picks it up
- Check monthly quota before processing
- Notify via knowledge_bridge: `source='vera'`, `target=<requesting_agent>`

### 4. Agent submit helper
Minimal CLI: `INSERT INTO queue` + report queue depth. See `~/scripts/gemini_submit.py`.

### 5. Vera cron
Schedule every 2-3 minutes. Prompt should be mechanical — "run the worker script."

## Rate Limits

- Stop batch on first 429, do NOT retry
- 2-3s minimum between API calls
- Track per-model limits (see references/)

## Quota Alerts

80% → heads up | 90% → warning | 95% → critical, stop non-essential

## Credentials

All keys in `/vibecoder/.env`: `UPPERCASE_PROVIDER_API_KEY=value`

## References

- `references/gemini-models.md` — Gemini Flash comparison, limits, quality benchmarks
- `references/gemini-quota-system.md` — Quota tracker design and monthly reset logic
