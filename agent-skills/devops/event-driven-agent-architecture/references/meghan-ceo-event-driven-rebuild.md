# Meghan CEO event-driven rebuild — case study (Sep 16-17 2026)

The full worked example this skill generalizes from. Meghan was the OpenClaw
`main` agent ("Meghan Alpha") but had been re-implemented as TWO bare 60s poll
orchestrators plus a disabled producer, and had drifted into a non-functional
state. The rebuild went: diagnose → root-cause → event-driven engine → OpenClaw
agent form → public repo.

## The as-found state (all broken)

| Artifact | State | Problem |
|----------|-------|---------|
| `/root/meghan_alpha.py` (Ollama qwen2.5:7b) | 60s poll loop | idle-skip guard present but weak model |
| `/root/meghan_alpha_kilocode.py` (KiloCode laguna-m.1:free) | 60s poll loop | NO idle guard → queried model every 60s with 0 intel |
| `/root/meghan_processor.py` (Tier-1 ingestion) | DISABLED | the producer that normalized Redis/A2A → intel_buffer; disabled = Meghan blind |
| `meghan_intel_bridge.py` (cron */5) | intel_buffer → Telegram | dumped "Cycle Output" boilerplate to Telegram chat 1116052367 where it died |
| `.openclaw/workspace/housekeeper/meghan_ceo_dream.py` | 2-6am cron | the ONLY healthy piece — the nightly strategic review |

Symptoms quantified: ~927 "Cycle Output" rows/day in intel_buffer, ~498 outbox
msgs/day to Telegram, ~95% "No decisions required" boilerplate, the rest a
pathological refusal loop ("cannot and will not generate/infer/speculate on
Meghan Alpha... identical question 58,711,1xx times").

## Root causes (three)

1. **Refusal loop** — both orchestrators' AnythingLLM memory query was the
   self-referential string `"What does Meghan Alpha know about the current fleet
   state, active projects, and critical priorities?"`. Safety-trained models read
   it as a disclosure probe and refuse. Fix: neutral query
   `"Summarize recent fleet status, open issues, and pending decisions."`.
2. **Idle spam** — the KiloCode orchestrator had no `idle_skip` guard. Fix:
   `idle_skip = not pending and not a2a_context` + `elif not idle_skip:` on the
   error/ack branches so idle ≠ `consecutive_errors++`.
3. **Blind** — `intel_buffer` had zero rows targeting `meghan-alpha`; the Tier-1
   producer was disabled, so nothing ever woke her with real input.

## Fix order (what worked)

1. Rewrote `meghan_intel_bridge.py` to route GENUINE decisions → SBOS
   `action_items` (worker routing brian/meghan-alpha/altair), drop idle, gate the
   refusal alert; removed the Telegram outbox writes. (First version leaked
   boilerplate into SBOS — see the word-boundary + negation-guard pitfalls.)
2. Fixed the poison query + added `idle_skip` in both orchestrators.
3. Built the event-driven engine `/home/successbrian/ceo-agent/ceo_agent.py`
   (LISTEN/NOTIFY) + `schema.sql` (table + `ceo_wakeup_trigger`) — verified
   end-to-end: INSERT intel → trigger → wake → real LLM decision → intel_buffer.
4. **Correction:** Brian — "she should be an OpenClaw agent." Retired the
   standalone `ceo_agent.py` + `ceo-agent.service`; gave Meghan a real OpenClaw
   home (`agentDir/IDENTITY.md` + `models.json` + `memory/`) and set
   `openclaw.json` `agents.list` `main` → `agentDir` + `deepseek/deepseek-reasoner`.

## Key file paths

- `/home/successbrian/.openclaw/agents/meghan/agent/IDENTITY.md` — event-driven CEO SOUL
- `/home/successbrian/.openclaw/openclaw.json` — `agents.list` (authoritative model binding)
- `/home/successbrian/scripts/meghan_intel_bridge.py` — decisions → SBOS router
- `/home/successbrian/ceo-agent/` — the standalone engine + public repo (retired locally, kept as open-source product `github.com/successbrian/ceo-agent`)
- `ecosystem_central.public.intel_buffer` — the durable intel contract
- `ecosystem_central.public.action_items` — SBOS queue for routed decisions

## Still open

- **Un-blind Meghan** — wire producers to `INSERT` intel targeting `meghan-alpha`
  (the wake mechanism is ready; producers are not).
- **Model upgrade** — qwen2.5:7b is too weak; DeepSeek reasoner is configured but
  the agent-level `models.json` is gateway-managed (see pitfall).
- **Gateway OOM** — `openclaw-gateway` intermittently OOMs (Node heap) and
  auto-restarts; pre-existing, unrelated to this work.
