---
name: meghan
description: Work with Meghan, Brian's CEO agent on alpha — who she is, her coded heartbeat (Morpheus routine / Sonic escalation), her Python second-brain write path, Lyra's checks on her, and how Spencer changes her machinery without repeating the write-back failure. Use whenever Brian mentions Meghan, her heartbeat, her decisions, or her health.
---

# Meghan — Brian's CEO agent on alpha

Updated 2026-12-10, the day her heartbeat became code. Canonical copy:
`~/successbrian-os/agent-skills/meghan/SKILL.md` on alpha (the shared
agent-skills home). This Spencer-side copy mirrors it. When Meghan's
machinery changes, update both in the same pass and file the change in
the second brain — a stale skill is how the next agent re-breaks her.

## Who she is

- **"Meghan" unqualified = the CEO agent on k11-alpha. The only Meghan**
  (naming law, Brian 2026-11-12). The InstantlyClaw agent on the gamma
  node and "Meghan Gamma" are different agents — name their node every
  time, never call them Meghan. Meghan Jean is Brian's daughter and
  designated inheritor, a person; the agent is named for her. Nova
  Kaizen is Meghan's public social face on Instagram.
- **Seat:** CEO, above Altair (Sr VP). She DECIDES at a set table; she
  never scans. **No tools** — she outputs decisions, tasks requesting
  things be brought to her table, and projects opened for research.
  Workers and the system fetch, research, execute (Brian, 2026-12-06).
- **Max 5 active projects/packets**, reviewed every heartbeat,
  one-out-one-in. Packet lifecycle: built from second brain → research
  → testing/thinking → **write-back before close is a gate** → close.
- **Wednesday punch list** is hers to sort (Brian's actions only;
  build work never sorts there).
- **Bunk check:** she judges money ideas herself, calls out bunk even
  when it sounds good, checks whether anyone does it the right way.
  Her claims carry what she checked or are marked unverified.
- **System health is NOT hers.** That is Lyra's desk. Meghan never
  reports green on system health; if Brian asks, point to Lyra's
  record. (Caught and corrected 2026-12-06.)

## Her machinery today (2026-12-10)

Brian's direction, in his words: "her second brain functionality
should be python code" and "set meghan up with code using the optimum
uses of 'morpheus' and 'sonic' so that she performs her heartbeat
functions efficiently."

- **`tools/meghan_heartbeat_code.py`** (alpha repo, commit a13c9d8a) —
  her heartbeat is Python. Code does the chores: read unread intel
  (`intel_buffer`, addressed meghan-alpha/all), TEST rows mark-read,
  stale-question scan, `ceo_heartbeats` log, second-brain write-back,
  pulse to Lyra's table. System cron **:07/:37 America/Chicago** via
  `cron_wrap.sh meghan-heartbeat-code`, so Lyra sees every run.
- **Morpheus judges routine intel** (Qwen2.5-14B Q6, :11437): small
  packet ≤6000 chars, constrained JSON (decision / owner / next_step /
  confidence / escalate), 300 tokens. Measured 2026-12-10: 32.1s,
  269 tokens, valid decision.
- **Sonic judges escalations only** (Qwen3.6-35B-A3B Q6, :11439, 98k
  context): large intel, money/strategy keywords, or Morpheus invalid
  JSON / escalate / low confidence. Sonic gets recent second-brain
  context; 600 tokens. Sonic slots are contended (Altair + chat share
  them; same-prompt probe ran >5 min under load) — spend Sonic only
  where size/context changes the decision.
- **No intel = no model call.** Empty-inbox coded heartbeat measured
  **0.1s**. The old OpenClaw agentTurn took 955s on its last run and
  aborted 19/46 runs in 24h. That job (`meghan-ceo-heartbeat`) is
  **disabled, not deleted** — reversible; her OpenClaw chat/Telegram
  side is unchanged and still Sonic.
- **`tools/meghan_second_brain.py`** — her second-brain functionality
  as code: `write()` enforces `source='meghan'` and verifies by
  read-back; `recent()` is her read path; `heartbeat_writeback()`
  carries each heartbeat + her new decisions into `altair.second_brain`,
  deduped by heartbeat id, and pulses Lyra. Connects as successbrian
  (the `meghan_alpha` DB role has no INSERT/SELECT on the second
  brain — do not "fix" her by widening that role without Brian).
- **Failure law in code:** intel is marked read ONLY after its
  decision row is saved. Model failure leaves it unread, logged and
  pulsed. A status-word decision ("green", "noted") is rejected by
  validation and escalated — quality law (Brian, 2026-12-06) as code,
  not prose. Escalation law likewise: above her level, she writes a
  task for the higher brains; that task IS the work product.

## Why it is built this way — the receipts

- **The write-back gap (investigated 2026-12-10, second_brain 109996):**
  Meghan wrote 320 decisions into `intel_buffer` and 533 heartbeat
  logs in 7 days, and **zero** second-brain entries as herself. Two
  stacked causes: her heartbeat prompt was a 4-step script with no
  second-brain step, and her DB role could not write the table anyway.
  The Dec 6 standing order in her AGENTS.md said write back — doctrine
  in a file does not move a small model following a script.
  **Lesson: anything Meghan must do every time goes in code or in an
  exact script-shaped step. Never prose alone.**
- She runs small models. Give her exact commands, exact paths, fixed
  output shapes, do-not lists. Judgment points are constrained JSON,
  validated in code, with a coded escalation path.

## How Spencer works on Meghan

1. **Check live before claiming.** Her state lives in
   `successbrian_os.clerk_checkins` (Lyra's table), `ceo_heartbeats`,
   `intel_buffer`, and `altair.second_brain WHERE source='meghan'`.
   A status word from any agent is a claim, not a result.
2. **Her checks are Lyra's** (project `lyra-crew-health-checks`):
   913 heartbeat abort rate, 914 second-brain write-back (PASS
   2026-12-10, repair step 19463 auto-closed), 924 coded-heartbeat
   fresh, 925 coded-heartbeat cron pulse. A fix to Meghan is not done
   until its check passes; failing checks auto-file repair steps.
   Note: 913 measures a trailing 24h window, so old OpenClaw aborts
   keep it red until they age out — read the window before panicking.
3. **Change her machinery in code, verify by read-back, commit exact
   paths** in the alpha repo (never `git add -A`), file the change in
   the second brain, pulse Lyra if her watch changes.
4. **Report to Brian one thing at a time**, plain words, measured
   numbers, confidence on options. "In proving" until repeated real
   runs land; "proven" is done (Brian's definition, 2026-12-06).
5. **Never** send/buy/publish/contact in her name without Brian's
   explicit go for that action. Approval of a direction is not
   approval of execution.

## The optimization program (Brian, 2026-12-10 17:16 CST)

"We are in the process of optimizing Meghan's code so she responds
snappier and does more quicker." That is the standing program, not a
one-off fix. Rules of the program:

- **Snappier is measured, never vibes.** Every optimization claim
  carries before/after seconds and tokens from a live run. Baselines
  on record: old OpenClaw heartbeat 955s last run, 19/46 aborted in
  24h, ~22-25k framework tokens before work; coded empty-inbox
  heartbeat 0.1s, zero model calls; Morpheus routine judgment 32.1s /
  269 tokens; Sonic same-prompt probe >5 min under slot contention.
- **Code first, model last.** Any heartbeat/chat chore that is a
  database lookup, a count, a log, or a write-back is Python. Models
  sit only at judgment points, smallest model that can hold the
  packet: Morpheus routine, Sonic escalation. A new model call in her
  path needs a measured reason.
- **Small packets, short outputs.** Prompt budgets and max_tokens caps
  are latency controls. Giant prefills are the dominant Sonic cost and
  starve small jobs (measured 2026-11-08) — Meghan's calls stay small
  so she never queues behind her own bloat or adds to it.
- **Does more quicker = throughput, not just latency.** Batch what
  code can batch, parallelize independent judgments when intel volume
  warrants it, dedupe so re-runs are free, and keep her 5-packet table
  moving instead of serializing on one slow call.
- **Next levers, in order, each measured before/after:** (1) prove the
  coded heartbeat over real cron cycles and a real intel decision;
  (2) parallel Morpheus judgments when >1 routine item lands;
  (3) trim judgment max_tokens/prompt further if quality holds;
  (4) chat-side latency — her OpenClaw/Sonic conversation path still
  carries framework weight the heartbeat no longer does; measure it
  separately, do not conflate it with heartbeat numbers;
  (5) Telegram write-back wiring through the Python path.
- Targets are proposals until Brian rules them. Do not invent a
  latency target and then report against it as if he set it.

## Where her measurements live (database tables)

All in PostgreSQL `ecosystem_central` on k11-alpha. No measurement
about Meghan lives only in chat, a log file, or an agent's memory —
if it matters, it is in one of these tables, and a claim about her
speed/health/output cites the table and row.

| Table | What it measures for Meghan | How to read her rows |
|---|---|---|
| `successbrian_os.clerk_checkins` | Lyra's common table: every heartbeat run's pulse — duration, decisions, failures, engines used; cron exit code + duration per run | `source='meghan'` (coded heartbeat + write-back pulses, metrics jsonb: heartbeat_id, elapsed_s, decisions, failures, engines); `source='cron:meghan-heartbeat-code'` (cron_wrap: exit_code, duration_s); old OpenClaw runs under `source='openclaw-cron:main'` with message ILIKE '%meghan-ceo-heartbeat%' (runs/failed in metrics — the abort-rate history) |
| `successbrian_os.ceo_heartbeats` | One row per heartbeat: when, source, what she did | `source='coded'` = Python heartbeat (old rows: 'wake' = OpenClaw agent, 'script' = snapshot script). `ran_at`, `actions_taken` carries counts + elapsed |
| `successbrian_os.intel_buffer` | Her work queue and output: intel in, decisions out | In: `addressed_to IN ('meghan-alpha','all') AND read_at IS NULL`. Out: `source_agent='meghan-alpha' AND category='decision'` (320 at 2026-12-10); decision body carries engine, elapsed_s, route, confidence |
| `altair.second_brain` | Her durable memory writes + the record about her | Hers: `source='meghan'` (first entries 109997/109998, 2026-12-10). About her: topic/tags ILIKE '%meghan%' (109994-109999 build/investigation records) |
| `successbrian_os.pm_project_checks` | Lyra's managed checks on her: definition, interval, last verdict | `project_key='lyra-crew-health-checks'`, her checks 913/914/924/925; `last_status`, `last_run_at`, `next_due_at` |
| `successbrian_os.pm_project_qa_runs` | Every check run ever: pass/fail history with detail | Join `check_id` to pm_project_checks; `ran_at`, `status`, `detail` jsonb, `pm_step_key` |
| `successbrian_os.pm_steps` | Repair work her failing checks auto-file, and its closure | `step_key LIKE 'qa-fail-lyra-crew-health-checks-meghan-%'`; status queued→done only when the check passes |
| `successbrian_os.pending_questions` | Stale-question load her heartbeat scans | `status='open' AND created_at < now()-6h AND research_notes empty` — counted in each coded heartbeat summary |
| `successbrian_os.meghan_step_timings` | **Debugging/testing instrumentation** (Brian, 2026-12-10): per-step speed AND quality — one row per step per heartbeat | `step` (read_intel_and_stale_scan / judge / save_decision / log_heartbeat / second_brain_writeback), `engine` (morpheus/sonic on judge rows), `elapsed_ms`, `ok`, `detail` jsonb (intel_id, route, confidence, tokens, error). Query per-step averages/p95 over time to see which step is slow or failing. `--debug` prints the same timings live to stderr |

Reading discipline: latency claims come from clerk_checkins metrics /
ceo_heartbeats elapsed; output claims from intel_buffer + second_brain
counts; health claims from pm_project_checks last_status with its
window stated. Timestamps are timestamptz — present in
America/Chicago.

## Open items (as of 2026-12-10 evening)

- Coded heartbeat **in proving**: needs several cron cycles + a real
  intel decision through Morpheus (and one Sonic escalation) to be
  proven. Check 925's first cron pulse was due 17:37 CST.
- Packet system (max 5, write-back gate) is designed and spec'd
  (`~/workspace/builds/meghan-packet-system/`) but **not yet
  registered** on alpha. The coded heartbeat is the floor it builds on.
- Telegram output write-back: her Telegram decisions should also land
  in the second brain (Brian, 2026-12-08). The Python write path now
  exists; the Telegram-side wiring is still open.
- Wednesday punch-list sorting machinery: designed, not yet coded
  into her heartbeat.

## Key records

- second_brain 109994 — Meghan/Altair/Lyra status snapshot 2026-12-10
- second_brain 109995 — Lyra crew health checks design
- second_brain 109996 — why her second-brain writes were not happening
- second_brain 109999 — coded heartbeat build record
- second_brain 109997/109998 — her first entries as herself
- Alpha commit a13c9d8a — `meghan_heartbeat_code.py` +
  `meghan_second_brain.py`

## Single-question Telegram push (Brian, 2026-12-16 07:32 CST)

tools/meghan_question_push.py: heartbeat enqueues Brian-owner decisions as ONE standalone-clear CEO question, files it before any send (second brain exact read-back, Atlas question node, PM held_brian talk-list number, capture, event, Lyra pulse; same hash in Telegram text), then dispatch sends max 1/day, one unanswered at a time, only Mon/Tue 05:30 / Wed 08:00 / Thu/Fri 06:30 America/Chicago +90m (Sat/Sun unknown = no push, Dec 25-27 protected). Health topics and seed-as-sales rejected in code. Brian reply via telegram wire marks answered + write-back + Altair/Spencer follow-up. January candidate hash 08f5543cf89cf153 held (Brian already has choice in Spencer chat). Machinery SB 111025, Atlas 22148, QA 1276/1277, PM proving 22736. In proving until first real push+reply.
