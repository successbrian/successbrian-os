---
name: huddle-deliberation
description: "VP deliberation with DB persistence and live model repair."
version: 1.0.0
tags: [huddle, deliberation, vp, model-check]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Huddle Deliberation System

Daily VP deliberation: Altair + domain VP huddle, 3-round per topic, everything persisted to `ecosystem_central.huddle_*` tables.

## Architecture

```
huddle CLI → pick VP → hello + domain review → 3-round deliberation → DB + knowledge bridge → Meghan reviews
```

- Altair always left, VP partner right. Both think in parallel (ThreadPoolExecutor + asyncio).
- Meghan reviews daily as CEO — NOT in huddles. Reads knowledge bridge.
- No sub-agents or infrastructure — VP domain owners only.
- Previous huddle context injected into hello prompt.

## VP Registry (Database-Driven)

```sql
SELECT agent, domain, display_name FROM huddle_vps WHERE active = true;
```
Managed via DB, not config.yaml. Add: `INSERT INTO huddle_vps ...`. Remove: `UPDATE huddle_vps SET active=false`.

## Live Model Validation

Queries Kilo Code gateway at startup. Status: ✅ available, ⚠️ suboptimal (gemini), ❌ dead (laguna m.1).

### Model Repair Options
- `d` = Sonic / qwen-a3b (default)
- `nemotron` = nemotron 120b (what dealsdesk uses)
- `agent:model` = per-agent fix
- `skip` = leave as-is

**User preference: NEVER suggest kilo-auto/free or free-tier models. Power models only.**

## Database Tables (ecosystem_central.public)

Full schema with SQL → `references/database-schema.md`

| Table | Purpose |
|-------|---------|
| `huddle_sessions` | One per huddle (agents, status, topics, rounds, summary) |
| `huddle_messages` | Every message (topic, round_num, agent, content, timing) |
| `huddle_agreements` | Per-topic agreements after round 3 |
| `huddle_tasks` | Extracted tasks (agent, task, status) |
| `huddle_reviews` | Post-huddle reviews |
| `huddle_notifications` | Agent notifications |
| `huddle_vps` | VP registry |
| `huddle_followups` | Follow-up huddle requests detected after a huddle (linked via source_huddle_id FK to huddle_sessions) |
| `huddle_requests` | Pending upgrade potentials / cross-agent issues / CEO decisions (48h rolling window) |

## Commands
```
huddle              pick VP partner
huddle <agent>      huddle with specific VP
huddle --resume     resume stalled session
```

## Pitfalls
- **Python 3.12 bytecode**: After editing huddle, `rm -rf __pycache__/`. Stale .pyc runs old code.
- **Knowledge bridge in ecosystem_central**, not altair DB.
- **Nemotron 120b slow**: 300s timeout. DealsDesk hits 180-300s for complex prompts.
- **Gemini 2.0 flash**: insufficient bandwidth. Flag ⚠️, suggest Sonic or nemotron.
- **psql RETURNING id pollutes UUID**: `psql -c "INSERT ... RETURNING id"` returns the ID with a trailing newline and "INSERT 0 1" on the next line. Always use `--no-align --tuples-only` flags when capturing IDs from psql output. If still noisy, pipe through `tr -d '[:space:]'`. Always validate the captured UUID before using it in subsequent INSERTs — a polluted UUID causes silent failures across all child tables (messages, agreements, tasks).

## Execution Modes

Two valid ways to run a huddle:

1. **CLI-driven** (`huddle <agent>`): Uses the CLI command, spawns actual LLM calls for each side, model validation at startup. Best for live interactive sessions with Brian present.

2. **Subagent-driven** (manual DB inserts): The agent role-plays both Altair and the VP, writing messages/agreements/tasks directly to DB tables. Use when running as a delegated subagent. Still produces a formal report. Round structure: round 0 = hello + domain review + agenda, rounds 1-N = one per agenda item (multi-turn within each topic), final round = synthesis + wrap-up.

3. **Autonomous Cross-VP Huddle** (Aug 9, 2026): Runs without Brian initiation. Enrichment Specialist as left anchor, domain VPs on right. Orchestrated by `/home/successbrian/scripts/autonomous_huddle_executor.py` (daemon, checks every 60s). **DEPLOYED Aug 23 2026 as systemd service** — previously documented as "cron every 15 min" but never actually deployed. Checks `public.autonomous_huddle_schedule`, starts sessions via `start_cross_vp_huddle()`, runs 3 A2A deliberation rounds, extracts agreements, creates SBOS goals/projects/tasks, flags Altair for review via knowledge_bridge. See `references/autonomous-huddle-system.md` for full architecture.

**Deployment fix (Aug 23 2026):**
- Created `/etc/systemd/system/autonomous-huddle-executor.service` with `Restart=always`
- Fixed `RealDictCursor` bug: integer columns (e.g., `max_rounds`) returned as strings — cast with `int(sched["max_rounds"])`
- Environment variables quoted in systemd unit: `Environment="PG_CONN=..."`
- Service enabled+started, all 8 schedules now running (6 enrichment-specialist huddles 4x/day on Crew 2 days, 2 meghan-alpha weekly huddles)

**Current autonomous schedule (Aug 9, 2026):**
- 6 VPs (Oliabo Lead, Got Backup, Real Estate Lead, OneTrade, DealsDesk, LynkedUP): Mon/Tue/Thu/Fri 9:00 AM (Crew 2 days)
- Vera: Daily 7:30 AM
- Total: 13 huddles/week

## Huddle Report

After each huddle, write a formal markdown report to `~/.hermes/profiles/altair/huddles/YYYY-MM-DD_<vp-agent>.md`. See `references/huddle-report-template.md` for the standard format.

For one-on-one subagent huddles (Altair + single VP), a richer format with embedded system snapshots and round-by-round deliberation is preferred. See the Aug 8, 2026 Altair×Lyra huddle at `~/.hermes/profiles/altair/huddles/2026-08-08-altair-lyra-huddle.md` for the full pattern: pre-huddle real-data snapshot → agenda statement → VP response (CRITICAL/WARNING/OBSERVATION) → deliberation per item → structured output (prioritized agenda, decisions table, action items with "can execute now?" flag, Brian-needed decisions, verification checklist).
