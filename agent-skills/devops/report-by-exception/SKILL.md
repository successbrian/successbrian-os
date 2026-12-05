---
name: report-by-exception
description: Silence healthy noise — report only deltas, never all green.
tags: [chatter-reduction, silence, noise, sbos]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Report By Exception (Silence = Healthy)

## The Rule

**Silence is the default. Speak only when something changed.**

The ecosystem's single biggest waste is agents and cron jobs emitting "all systems nominal", "no action taken", "everything green", "standing by", "no gaps found". These are LOG LINES, not messages. They should never reach Brian, never hit the outbox, never be a cron deliverable.

## What Counts as a Delta (worth speaking)

1. **Something changed** — a metric crossed a threshold, a new lead appeared, a service state flipped
2. **Something broke** — and ideally, AFTER it's been fixed (report the fix, not the break)
3. **A real win** — deal closed, enrichment hit target, pipeline restored
4. **A real lead** — a genuinely great prospect (name + why they matter)
5. **A novel idea** — something worth Brian's attention
6. **A decision needed** — only Brian can resolve it

## What Is Silence (never speak)

- "All systems nominal" / "everything green" / "no gaps found"
- "Cycle #N completed — no action taken"
- "Standing by" / "holding posture" / "awaiting input"
- "No new intel to process"
- "Heartbeat OK" (this is the DEFAULT silent reply)
- Routine status check-ins that found nothing

## The Filter Question

Before emitting ANY message, ask: **"Would Brian's life be worse if he never saw this?"**

- If NO → it's silence. Log it, don't send it.
- If YES → it's a delta. Send it as ONE line.

## Implementation: Where Chatter Lives

### 1. Agent-to-agent outbox (`successbrian_os.outbox`)

Agents broadcast "domain scan: no gaps — all systems nominal" to `target_agent='all'`. This floods the mesh.

**Fix:** Only write to the outbox when there's a gap/finding. Healthy scan = no write. The absence of a message IS the "all clear" signal.

### 2. Cron deliverables

Cron jobs with `deliver='all'` or `deliver='origin'` send their full output even when it's "nothing to report".

**Fix:** Use `no_agent=True` scripts that stay SILENT (empty stdout = no delivery), or prompt cron jobs to respond `[SILENT]` when there's no delta. See the `[SILENT]` convention in memory.

### 3. Heartbeat cycles

Agents run heartbeat cycles that always produce output. "Cycle #66468 nominal" is pure noise.

**Fix:** Heartbeat default reply is `HEARTBEAT_OK` (already silent). The bug is agents REPLACING that with verbose status. Restore `HEARTBEAT_OK` as the default.

### 4. Duplicate reporting

Same metric/alert reported every hour. Tracked in `public.dedup_log` (ecosystem_central).

**Fix:** Dedup before delivery. Content-hash against a Redis seen-set. A repeat within the cooldown window is silence.

## Quantified Reality (2026-09-02)

- `successbrian_os.outbox`: `sbos-watcher→all` = 285 msgs/day (mostly green status)
- `successbrian_outbox`: meghan-alpha = 43,902 msgs/day (idle cycles)
- `dedup_log` backfill: 2,316 duplicate groups = 6,950 redundant copies in 24h
- 267 registered cron jobs — many are "collection only" that still deliver output

## Deployed Fixes (2026-09-02, verified)

1. **sbos-watcher dedup** — `sbos_watcher.py` now hashes the observation+suggestion set and only re-broadcasts when it CHANGES (was re-broadcasting identical STUCK/SILENT/BLOCKED every 5 min = 285 msg/day for a single dead worker). Silence = healthy.
2. **meghan_intel_bridge idle filter** — `is_real_decision()` section-parsing drops idle "Cycle #N — no action" output. Result: meghan-alpha dropped from ~100 msg/hr to ~6 msg/hr (94% reduction).
3. **removed `personal_signups_hourly` metric** — the 0.0416/hr target (30/mo ÷ 720h) mathematically always fires (can't have 0.04 of a signup). This drove 253 alert rows in ~51h. Only daily (1/day) and monthly (30/mo) remain.
4. **record_sent UPDATE-first** — `successbrian-svc` no longer INSERTs a second row per delivered message (was 2 rows per delivery: one -1 queued + one positive). Now UPDATEs the queued row.
5. **[SILENT] convention applied** to production-reactions, production-tracker-hourly/daily, model-health-check, daily-goal-eval — all now respond [SILENT] when no delta.

## The [SILENT] Convention (for LLM cron jobs)

A cron job that runs an agent (LLM) and delivers its final response to a channel MUST be told to respond with exactly `[SILENT]` (nothing else) when there is no delta. Otherwise the agent invents a summary ("all systems nominal") which becomes chatter.

The prompt pattern:
> "If no NEW delta / nothing changed since last run, respond with exactly [SILENT] (nothing else). Never emit 'all X nominal' as a message — that's silence."

## Fix Priority (remaining)

1. **Meghan heartbeat double-write** — the source still writes every ~2 min to intel_buffer (filtered at bridge, but source volume remains). Fix: throttle the heartbeat write cadence.
2. **escalate_to_brian cooldown enforcement** — add DB-backed `escalated_at` timestamp so the cooldown survives process restarts (currently in-memory only).
3. **unknown dedup groups** — 15 groups with unknown root cause, investigate.

## Verification

- Outbox volume should DROP by 90%+ after fixes
- `dedup_log` copy_count should stop growing for resolved causes
- Brian should see only wins/leads/ideas/decisions — a few per day

## Related Skills

- `sbos-telegram-gateway` — the interception layer (dedup → classify → route)
- `fix-registry` — problem → fix mapping
- `self-healing` — execute auto-fixes silently
- `production-alert-remediation` — fix-first routing for production alerts
