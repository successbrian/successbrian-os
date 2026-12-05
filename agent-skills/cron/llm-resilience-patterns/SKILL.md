---
name: llm-resilience-patterns
title: LLM provider failure resilience
description: Detect failures apply free fallbacks self-heal
version: 1.0.0
author: Altair
license: MIT
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# llm-resilience-patterns

Detecting LLM provider failures, applying free fallbacks, and self-healing the provider chain.

## Key Lessons from Session

### DeepSeek Funding Hard Stop — RETIRED 2026-12-05
- The DeepSeek cloud lane is REMOVED (Brian's ruling, 2026-12-05). There is no DeepSeek balance, no top-up, and no DeepSeek-funded work.
- Sonic (local) is the base model; see the Local Model Gateway Health section below.

### Local Model Gateway Health (Sonic :11439 — was Colibri :8084 / DeepSeek-150B, removed 2026-10-04)
Sonic (`qwen-a3b`, Qwen3.6-35B-A3B Q6_K) serves on `127.0.0.1:11439` via
llama-server on the 780M Vulkan backend — so a wedged gateway fakes a
fleet-wide outage. (The old Altair-only DeepSeek-150B
(`DeepSeek-V4-Flash-reap-150b`) on `127.0.0.1:8084` via Colibri was removed
from alpha 2026-10-04, decision 150b-off-alpha-1004.) A green
endpoint does NOT mean inference works:

- **`GET /models` / `GET /health` returning 200 is NOT proof of health.** The
  scheduler answers those from an idle Python process while the actual
  inference worker is stuck. Always test with a real tiny completion
  (`max_tokens: 5`), not a models-list call — if that times out, the gateway
  is wedged/slow.
- **`/health` scheduler JSON** exposes `active`/`queued`/`capacity`.
  `capacity:1` + `active:1` = one request holds the single slot and everything
  else queues behind it.
- **Check the provisioning.** The old 150B ran CPU-only (`--gpu none`) at ~0.66
  tok/s and paid minutes of prefill per request — a misprovision, not a crash.
  It belonged on the 512GB/1TB build targets, not k11-alpha — and NOT the DL380s
  (128GB RAM each, no GPUs, no 4×4090s, no 768GB — corrected Sep 29 2026).
  Sonic runs on the 780M Vulkan backend; if it ever falls back to CPU-only,
  treat it the same way.
- **Check the real worker, not the scheduler.** The llama-server process is the
  inference engine — check `/proc/<pid>/status` `VmSwap`; >0 means
  swapping = RAM-starved. (Old note: the `coli serve` python process sat at
  ~0% CPU while the child `deepseek_v4` binary did the work at ~107% CPU —
  single core maxed.)
- **429 + timeout cascade**: a slow gateway backs up its queue (`--max-queue
  32`, `--queue-timeout 14400`), returns 429 to new callers, and downstream
  consumers (briefing generator, Morpheus Altair) then time out.
  Full diagnostic sequence + briefing-pipeline anatomy:
  `references/local-model-gateway-diagnosis.md`.

### SQLite PRAGMAs on n8n
- PRAGMAs must be set AFTER n8n starts (n8n overwrites some on startup)
- Persistent: journal_mode=WAL, busy_timeout, mmap_size
- Non-persistent: synchronous, cache_size, temp_store

### n8n Activation Errors
- respondToWebhook nodes need explicit `connections` in workflow JSON
- Missing connections → silent activation failure (no error, no execution)
- Test webhook endpoints after activation

### PostgreSQL Trigger Pitfalls
- Always DROP IF EXISTS before CREATE TRIGGER (duplicates happen)
- Verify CHECK constraints before INSERT (source_entity_type, priority type)
- GRANT ALL PRIVILEGES may be needed for tables without explicit grants

## DeepSeek Balance Check — REMOVED (2026-12-05)

This section documented the DeepSeek API key obfuscation pitfall. The DeepSeek cloud lane (and its API key) was removed by Brian's 2026-12-05 ruling; there is no key to check and no balance to verify.

## GitHub Models / Copilot Provider Auth

- `github-models` is an ALIAS for the `copilot` provider → `api.githubcopilot.com` (`COPILOT_BASE_URL`).
- **`api.githubcopilot.com` REJECTS Personal Access Tokens** — `400 "Personal Access Tokens are not supported for this endpoint"`. It needs a Copilot OAuth token via device flow, NOT the `ghp_` PAT that `gh auth token` returns.
- Key resolution order: `COPILOT_GITHUB_TOKEN` / `GH_TOKEN` / `GITHUB_TOKEN` env vars, then `gh auth token` CLI fallback (`_resolve_copilot_catalog_api_key`).
- Before any free-provider migration to GitHub Models, VERIFY endpoint reachability from the host (a real tiny completion, not `/models`) AND the token type — `models.github.ai/inference` and `models.inference.ai.azure.com` use a PAT; `api.githubcopilot.com` uses a Copilot OAuth token. Full detail: `references/github-models-copilot-provider.md`.

## Anti-Noise Rule: Don't Alert When Fallback Already Works (Oct 27 2026)

When a provider failure triggers an automatic fallback chain (config.yaml `fallback_providers`),
do NOT send repeated A2A/alert messages reporting the same failure. The system is working if
it's routing through alternatives — an alert that says "DeepSeek depleted, switching to Gemini"
is useless because the fallback chain does exactly that silently.

**Rule: Alert on failure only when fallback fails, not when fallback works.**
- DeepSeek depleted → fallback to Gemini/OpenRouter/free → SILENT (no alert needed)
- DeepSeek depleted → ALL fallbacks fail → ALERT with details
- Provider timeout → fallback kicks in → SILENT
- Fallback chain exhausted → ALERT immediately

**Why this matters:** In Oct 2026, agents were sending "funds_depleted" alerts every 5-7 minutes
via A2A to `unknown` — same message, 20+ times in an hour. The fallback chain was working fine.
This is pure noise that buries real problems under redundant status reports.

**What to check instead of alerting:** When you detect a provider issue, verify the fallback
config exists (config.yaml `fallback_providers` section), then continue working through the
alternative. Do NOT set up cron jobs or services that poll for the same issue and send the
same alert repeatedly. If a provider is consistently unavailable, that's a Brian decision
(top up or remove), not an alert condition.

**Exception:** Alert when the provider was specifically requested for a task (Brian asked for
it, or the task requires a specific capability the fallback doesn't have). Otherwise, adapt
silently.

## Deterministic-First Routing (code common ops, skip the LLM)

When the ecosystem repeats an operation thousands of times, route it to
deterministic Python before it ever touches DeepSeek/Morpheus/Penny. The
dominant pattern is the service-stall triplet ("Verification: Confirm X is
active", "Analysis: root cause of X stall", "Action: Restart X") — ~20k tasks.

- `~/bin/common_ops.py` is the route-first layer: a registry of
  (op_name, compiled_regex, executor) triples. `altair_goal_loop.py` calls
  `run_deterministic(goal)` in `main()` BEFORE the DeepSeek plan step — a
  matching goal finishes in seconds instead of ~45 min of the old DeepSeek-150B.
  Full architecture + op list: `references/deterministic-ops-layer.md`.
- **Split `match()` from `run()`.** `match(title, desc)` is pure regex (no side
  effects, no slow subprocess); `run(name, ...)` executes. Classification must
  never execute — a router that ran `du` during classification made a
  verification pass 3x slower. Classify cheap, execute once.
- **Multi-line strings: never embed backslash-n escapes in f-strings** — the
  patch/write_file tools mangle literal backslashes. Build with
  `chr(10).join([...])` (or a newline-literal join). Verify real newlines with
  `chr(10) in s`, and no stray literal backslash-n with `(chr(92)+"n") in s`.
- **Cron-failure diagnosis** reads the Hermes cron store:
  `~/.hermes/profiles/altair/cron/jobs.json` (job `last_status`/`last_error`)
  plus `executions.db` (SQLite run history). Group failures by substring cause
  (missing script / provider-model drift / non-zero exit / no-delivery).

## Sonic Custom Provider — OpenRouter Alias for DeepSeek (Oct 31 2026)

"Sonic" is NOT a standalone model or gateway. It is a **custom: provider
alias in config.yaml that routes to OpenRouter** (`https://openrouter.ai/api/v1`),
giving access to DeepSeek models via Brian's OpenRouter API key.

- **Available models**: `deepseek-v4-pro`, `deepseek-v4-flash`, `deepseek-flash`
- **Balance location**: `v4pro_router_state.json` shows the OpenRouter account
  balance (e.g., $12.79), NOT a separate Sonic balance.
- **v4pro_router_state.json fields**: `model` (sonic), `provider` (custom:Sonic),
  `forced` (sonic), `last_check`, `balance`, `available`.
- **How to check**: Read `v4pro_router_state.json` — if `available: true` with
  positive balance, DeepSeek models via OpenRouter are available.
- **Provider resolution**: `custom:https://openrouter.ai/api/v1#...` in
  `provider_models_cache.json` maps to the OpenRouter endpoint.
- **NOT the same as**: local Sonic (`127.0.0.1:11439` serving `qwen-a3b` via
  llama-server — see Local Model Gateway Health section above). Those are
  completely separate systems with the same name.

## DeepSeek Balance via DB (no API key needed)

The "no reliable way to check balance from terminal" note above is now
superseded: there is a DB-backed balance history that does NOT require the
obfuscated API key.

- Query `successbrian_os.v4pro_balance_history ORDER BY checked_at DESC LIMIT 1`
  for the latest `(balance, is_available, checked_at, source)` row. The
  `source` column names the checker script (e.g. `v4pro_state_checker.py`).
- NEVER hardcode a DeepSeek balance anywhere (SOUL.md included) — it drifts.
  Consult this table or the live API. A `is_available=true` with positive
  balance is the green signal; a negative balance is the hard-stop signal
  from the "DeepSeek Funding Hard Stop" section.

## Verifying which model an agent is ACTUALLY running

When Brian asks "is <agent> running DeepSeek V4 Pro" (or any model), the answer
lives in three places, not one — and the heartbeat is usually the LEAST
informative:

1. **Config file is the source of truth.** Read
   `~/.hermes/profiles/<agent>/config.yaml` → `model.provider`,
   `model.default`, and crucially `fallback_providers`. An agent pinned to a
   free model (`model.default: kilo-auto/free`) with `fallback_providers: []`
   (empty list) will NEVER route to DeepSeek V4 Pro, no matter how much paid
   balance is sitting available. This is the #1 false assumption: "balance is
   available → agent is using it" is wrong; routing is gated by config, not
   balance.
2. **Balance check** (`v4pro_balance_history` above) tells you if the API has
   value available — a separate axis from what the agent is actually configured
   to run. Report both: config (what it runs) and balance (what it could run).
3. **Heartbeat services are usually "No LLM".** `<agent>-processor.service`
   (e.g. `meghan-processor.service`) is often a Tier-1 ingestion shim — it reads
   Redis/A2A, normalizes into PostgreSQL, and emits an aliveness heartbeat every
   ~60s. It does NOT record which model the agent reasons on. So "is it in her
   heartbeat?" is usually answerable only as: the heartbeat proves liveness,
   not model routing.

### Schema-location gotcha (agent/model tables scatter across schemas)

The agent/heartbeat/model tables do NOT share one schema. Always `\d` or check
`information_schema.tables` for the schema before querying:

- `successbrian_os.agents` — agent registry (meghan-alpha, meghan-gamma, etc.)
- `successbrian_os.ceo_heartbeats` — CEO wake snapshots
- `successbrian_os.worker_heartbeats` — per-worker heartbeat
- `successbrian_os.v4pro_balance_history` / `model_token_usage` / `model_capacity`
  / `model_demand` — model + balance telemetry
- `altair.a2a_agents` / `altair.os_agent_status` / `altair.agent_daily_status`
  / `altair.agent_dreams` — Altair-side A2A registry + daily reports
- `public.model_registry` / `public.ai_models` — model catalog

A `SELECT ... FROM agents` that errors "relation does not exist" usually means
you're in the wrong schema (it's `successbrian_os.agents`, not `public.agents`).

### OpenClaw gateway agents — models.json, NOT config.yaml

Some agents (Meghan, Lyra, the department managers) are NOT Hermes-profile
agents, so `~/.hermes/profiles/<agent>/config.yaml` is the WRONG file. They run
through the OpenClaw gateway and their model list lives at:

- `~/.openclaw/agents/<agent>/agent/models.json` — the full provider/model
  catalog (structure: `providers.<name>.models[]`, each with `id`, `baseUrl`,
  `api`, `apiKey`, `contextWindow`). Grep this for the model the agent can
  actually reach. A `"apiKey": "PUT_<X>_KEY_HERE"` is a DEAD placeholder, not
  a configured provider.
- `~/.openclaw/cron/jobs.json.migrated` — the gateway cron triggers (job name,
  schedule, id). This is where an agent's "wake" judgment trigger lives.
- The wake/judgment runs on the **gateway default model**, which may differ from
  the models.json list — and may be in failover (`FailoverError Unknown model
  kilocode/kilo/auto` in the gateway log means the default is failing over).

Meghan is the canonical case: see `references/meghan-ceo-agent.md`.

## Sonic Router Sub-Agent Mode (Nov 2 2026)

When DeepSeek V4 Pro is available via the Sonic/OpenRouter alias, the Sonic
router (`lane_orchestrate.py`) can use `delegate_task` to spin up parallel
Hermes sub-agents instead of calling local Penny/Morpheus workers.

**Current default mode** (local): Sonic plans chunks → dispatches to
`run_penny_chunk`/`run_morpheus_chunk` on local endpoints (:11438/:11437).

**Sub-agent mode** (when V4 Pro available): Sonic plans chunks → for each
chunk, calls `delegate_task(goal=chunk.prompt, context=shared_context,
role=leaf)` to spawn an isolated sub-agent → collects all sub-agent outputs
→ synthesizes final answer.

**Implementation approach**: Either (a) patch `lane_orchestrate.py` to check
`v4pro_router_state.json` before executing chunks and route to `delegate_task`
when available, or (b) create a thin wrapper script that wraps the orchestrator
and swaps the execution layer. The `delegate_task` calls run in parallel
(natively concurrent) so the sub-agent mode is actually faster than the local
model pipeline for CPU-bound workers.

**When to use sub-agent mode**: Brian's explicit directive — when V4 Pro is
available, use it for sub-agent execution. Falls back to local Penny/Morpheus
when balance is zero or `available: false`. This is a Brian preference, not
just a capability choice.

**Key advantage**: Sub-agents get full Hermes context (SOUL.md, skills,
second-brain, tools) — Penny/Morpheus are limited llama.cpp instances with
no skill access or DB connectivity.

**Key disadvantage**: Higher API cost (uses paid V4 Pro), longer cold-start
time per sub-agent, less predictable latency.

**Balance check**: Read `~/.hermes/profiles/altair/v4pro_router_state.json` —
`available: true` with positive `balance` → sub-agent mode ON.
