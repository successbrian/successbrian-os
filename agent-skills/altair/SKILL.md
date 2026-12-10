---
name: altair
description: Altair, Brian's Sr VP operations agent on k11-alpha — his seat rules, coded heartbeat (Morpheus routine / Sonic escalation), measurement tables, timeout root cause, and how Spencer works on him. Use whenever the work touches Altair's speed, heartbeat, wake, briefings, or operational state.
---

# Altair — Sr VP operations (k11-alpha)

Canonical copy: alpha `~/successbrian-os/agent-skills/altair/SKILL.md`.
Mirror: Spencer's `~/workspace/custom-skills/altair/SKILL.md`. Keep both
identical; machinery changes update both in the same pass + a
second-brain filing.

## Who he is

- **Altair** = Sr VP operations, Brian's daily talker. Hermes profile
  `altair` on k11-alpha, model Sonic (qwen-a3b, 98k ctx).
- Meghan decides (CEO, 5 packets); Altair keeps work moving (4 project
  kinds); Lyra owns system health. Desk conflicts escalate to Meghan.
  System health is never Altair's or Meghan's desk — it is Lyra's.

## His 4 project kinds (approved 2026-12-06)

1. **Lane-keeping / production** — Sonic, Morpheus, Penny, Einstein fed;
   queues draining; checks 4x/day in design, coded every heartbeat now.
2. **Execution of decided work** — does not re-decide.
3. **Brian's day** — calendar/priorities, carry-forward; nothing waits
   on Brian (Altair flags parked-on-Brian items).
4. **Desk coordination** — conflicts escalate to Meghan.

Flex work: at most 2 of his 4 may be higher-level flex packets.
Heartbeats do the work 24/7 so Brian<->Altair chat is simple and fast
(Brian, 2026-10-24): see pressing issues, figure out, start processes,
start ingestion, start planning — chat is a decision surface over
prepared material. Heartbeats solve worker issues (diagnose + start/
restart inside authority; never override a ruling).

## The optimization program (Brian, 2026-12-10)

Same program as Meghan: optimizing his code so he responds snappier
and does more quicker. Code his logic and flow as much as possible;
Morpheus + Sonic combo like Meghan; debug/testing code measures how
well it is improving. Snappier is measured before/after, never vibes.
Targets are proposals until Brian rules them.

## Why he timed out (measured 2026-12-10)

`agent_wake.py` ran `hermes -p altair -z <packet>` every 30 min. The
packet is ~769 tokens; the Hermes framework context around it
(AGENTS.md 22KB + skills snapshot + tools) is tens of thousands of
tokens loaded onto Sonic, whose 4 slots were saturated by agent jobs
(one 24,915-token prompt, 0 processed). A one-line "Reply ALTAIR_OK,
no tools" prompt timed out at 240s live. Every wake hit the 1,200s cap
producing nothing. Lesson, same as Meghan: framework heartbeat paths
burn model time; chores belong in code.

## Current coded machinery (2026-12-10, in proving)

- **`tools/altair_heartbeat_code.py`** — cron :05/:35 (flock +
  cron_wrap `altair-heartbeat-code`), replacing the wake (disabled,
  reversible; crontab backup `~/logs/crontab-backup-20261210-altair-coded.txt`).
  - `collect_state()` codes all 4 kinds deterministically:
    lane_keeping (engine /health Morpheus/Penny/Sonic),
    execution_state (decider packages, oldest breakdown, QA failing,
    pm_steps), brian_day_state (decision queue pending, held_brian,
    stale questions), desk_coordination (crew checks failing, active
    clerk sources).
  - `candidates()` ranks action candidates by rule (engine down 100,
    QA>=50 90, breakdown>=100 85, decision queue>=50 80, crew checks
    75, stale questions 60). The model picks/refines ONE candidate —
    it never invents the list. This fixed the generic first judgment.
  - **Morpheus** (:11437) routine judgment, 250 tokens, temp 0.2,
    timeout 180s. **Sonic** (:11439) only on Morpheus failure /
    escalate / confidence <0.6, 500 tokens, timeout 420s.
  - Decision saved to `intel_buffer` (source_agent='altair',
    category='decision', engine/elapsed/confidence in body); pulse to
    Lyra in `clerk_checkins` source='altair'.
  - First live run: 155.1s total under fleet contention (Morpheus
    154.8s / 356 tokens vs 32s for Meghan earlier — contention is
    measured, not guessed). State read 174ms.
- **Debug/testing**: every step timed ms + ok/fail + engine/tokens/
  confidence into `successbrian_os.altair_step_timings`;
  `--debug` prints live; `report` CLI gives 7-day per-step runs /
  avg_ms / p95_ms / failures — the improvement evidence.
- Pulse-only `altair_heartbeat_pulse.py` still runs :05/:35
  (gateway_alive proof-of-life; candidate to fold into coded heartbeat).
- Agent-cycle coded checks every 30m (`agent_cycle.py --agent altair`)
  file findings; dispatcher completes fast; state cache every 2m.
- Briefings: standup 08:30, sync 13:30 weekdays, Sunday 19:00 +
  nudge 19:30 (`~/bin/altair_briefing.py`); Dec 10 13:35 briefing
  timed out — fallback owed.

## Where his measurements live (ecosystem_central, alpha)

| Table | What | Read his rows |
|---|---|---|
| `successbrian_os.altair_step_timings` | Per-step speed + quality, one row/step/heartbeat | step (lane_keeping/execution_state/brian_day_state/desk_coordination/judge/save_decision), engine, elapsed_ms, ok, detail |
| `successbrian_os.clerk_checkins` | Lyra pulses | source='altair' (coded), 'altair-heartbeat' (pulse), 'cron:altair-heartbeat-code', 'hermes-cron:altair' (job sweeps) |
| `successbrian_os.intel_buffer` | Decisions out | source_agent='altair' AND category='decision' |
| `altair.second_brain` | Durable record | topic/tags ILIKE '%altair%'; his own writes owed (none in 7d top sources at dig) |
| `successbrian_os.pm_project_checks` | Lyra checks on him | lyra-crew-health-checks 915 altair-coded-heartbeat-fresh, 916 worker-drain, 917 state-snapshot, 918 goal-progression, 919 clerk queue |
| `successbrian_os.decider_packages` | Execution load | status counts; breaking_down oldest first |

## Known wrong (dig 2026-12-10, second brain filed)

- sbos-worker-drain / sbos-state-snapshot scripts missing (hundreds of
  failures); goal-progression failing; clerk queue stuck.
- issues_open 568,266; QA failing 105+ and growing — counting the pile
  is not draining it.
- Profile bloat: AGENTS 22KB, stale context .md pile, multiple .env.bak.
- No Altair-sourced second-brain writes recently — write-back owed,
  Python path like Meghan's.
- Chat path still framework-heavy on Sonic; measure separately from
  heartbeat numbers.

## How Spencer works on him

- Check live before claiming: clerk_checkins, altair_step_timings
  report, decider/QA counts. Timestamps America/Chicago.
- One thing at a time to Brian, plain words, confidence % on options.
- Exact-path git commits on alpha, never `git add -A`. Verify by
  read-back. "In proving" until cron cycles + real judgments pass.
- No outward action in Altair's name without Brian's explicit go.
- Register work in Atlas as individual prioritized projects (Meghan
  precedent: proj:meghan-optimization + 15 ranked children).
