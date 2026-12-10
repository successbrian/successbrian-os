---
name: sbos_maintenance
description: Maintain SuccessBrian OS for Brian — seat health checks (Meghan/Altair/Lyra), Lyra managed checks, deep digs, coded heartbeats with Morpheus/Sonic routing, step-timing instrumentation, Atlas prioritized projects, seat skills, and second-brain filing. Use for any SBOS health, speed, heartbeat, timeout, or ecosystem-maintenance work.
---

# SuccessBrian OS maintenance

Codified from the 2026-12-10 session (Brian + Spencer): Meghan, Altair,
and Lyra checked, dug, coded, instrumented, skilled, and registered —
in one pass, measured at every step. Canonical copy: alpha
`~/successbrian-os/agent-skills/sbos_maintenance/SKILL.md`; mirror
`~/workspace/custom-skills/sbos_maintenance/SKILL.md`. Keep identical;
update both + second-brain filing in the same pass as any change.
Seat skills: `meghan`, `altair` (same dual-home rule). Ecosystem growth
skill still runs on every chat; this skill is the maintenance playbook
inside it.

## Standing laws that govern maintenance

- **Write into Brian's ecosystem, not Muse.** Alpha Postgres
  `ecosystem_central`, repo `~/successbrian-os`, Atlas, second brain.
  Muse-side files are interim mirrors, labeled as such.
- **Doctrine isn't done until it's code.** A standing order in a
  markdown file a small model must remember is not machinery. If it
  matters, it is Python, a check, or a table constraint.
- **Measured, never vibes.** Every health/speed claim cites table +
  row + window, times in America/Chicago. Before/after seconds and
  tokens for every optimization. Measuring words, not judging words.
- **Maybe Rule:** Brian's "maybe" = Spencer states judgment with
  confidence. 98%+ like → build it in. 80%+ hate → plan another.
  Middle → research/report or ask one by one. Placement held to same bar.
- **One thing at a time** to Brian: plain words, why, one question,
  many numbered options in plain text, confidence % on each.
- **Approval of direction ≠ execution.** Outward actions (send, buy,
  publish, contact, deploy outside alpha) need explicit go. Internal
  reversible fixes inside a ruled direction: do them, report measured.
- **Done = tested/proven.** Earlier stages are "in proving" — repeated
  real runs earn "proven". Never claim complete early.
- **Revenue outranks infrastructure.** Blogs/publishing with a date on
  them beat maintenance, except a fix that directly frees capacity for
  tonight's revenue work (e.g. disabling seat jobs eating Sonic).
  Register the rest in Atlas so it waits without being forgotten.
- Exact-path git commits on alpha, never `git add -A`. Verify every
  write by read-back. Disable before delete; reversible first.

## The seats

- **Meghan** — CEO agent, OpenClaw `main` on alpha, Sonic. Decides at a
  table, no tools, max 5 packets. Naming law: "Meghan" unqualified =
  this agent; Meghan Jean is Brian's daughter; gamma agents name node.
- **Altair** — Sr VP operations, Hermes profile, Sonic. 4 project kinds:
  lane-keeping, execution, Brian's day, desk coordination.
- **Lyra** — system health. Her common table is
  `successbrian_os.clerk_checkins`; everything pulses IN there, she
  reads presence and absence. Health is never Meghan's/Altair's desk.
- Engines: **Morpheus** Qwen2.5-14B Q6 :11437 routine judgment;
  **Penny** 7B :11438; **Sonic** Qwen3.6-35B-A3B Q6 :11439, 98k ctx,
  escalation/deep judgment. Giant prefills are the dominant Sonic cost
  and starve small jobs — keep packets small, outputs capped.

## Playbook 1 — seat status check ("how are X, Y, Z doing?")

Read live, never memory: clerk_checkins pulses/failures 24h per source,
heartbeat tables, cron job last status/duration (OpenClaw sqlite
`~/.openclaw/state/openclaw.sqlite` cron_jobs; Hermes job sweeps in
clerk_checkins `hermes-cron:*`), decision/intel queue counts, second
brain writes by source. Report alive/pulsing vs clean separately;
name broken machinery with counts. File snapshot to second brain.

## Playbook 2 — Lyra managed checks (issues become managed)

An issue isn't managed until it has a check; a fix isn't done until
its check passes. Reuse existing machinery, never a new pile:
`successbrian_os.pm_project_checks` + `tools/pm/project_qa.py run-due`
(cron :01/:31); on_fail auto-files a repair step in `pm_steps`,
on_pass closes it; history in `pm_project_qa_runs`; evidence stays in
clerk_checkins. Crew health lives in PM project
`lyra-crew-health-checks` (owner lyra). Check commands must measure,
not error — test quoting live; a check that errors is not a FAIL
verdict. Trailing-window checks stay red until old failures age out;
say so. When machinery is replaced, retarget the check same pass
(e.g. 915 agent-wake → altair-coded-heartbeat-fresh).

## Playbook 3 — deep dig (delete / improve / add / optimize / fallbacks)

Brian's definition: review what EXISTS and is DOCUMENTED; every claim
traces to an artifact a checker can re-open; undocumented = reported
as not documented. Sequence: clarity (incl. exclusions) → dig →
discussion → more digs → presentation. Audit: code files, cron/timers,
framework config + enabled jobs on the seat, workspace/profile context
sizes, stale references, duplicate paths, session/workspace bloat,
missing scripts, queue depths. Categorize findings
delete/improve/add/optimize/fallbacks with evidence + confidence.
File full report to second brain same pass. Right-vs-wrong framing
when Brian asks how a seat is doing.

## Playbook 4 — coded heartbeat (the timeout cure)

Framework heartbeat paths (OpenClaw agentTurn, Hermes wake) load tens
of thousands of context tokens onto saturated Sonic and time out
producing nothing — measured: Meghan 955s/aborts, Altair 1,200s every
run, one-line prompt 240s. Cure, both seats:

- **Code does chores**: read queues/state, deterministic scans,
  candidate ranking by rule, save decisions, log, write-back, pulse.
- **Morpheus routine judgment**: small packet, JSON contract
  (decision/action, owner, next step, confidence, escalate),
  max_tokens capped (~250-300), temp 0.2, timeout 180s.
- **Sonic escalation only**: large/money/strategy keywords, Morpheus
  invalid/escalate/low-confidence. 500-600 tokens, timeout 420-600s.
- **No work = no model call.** Empty inbox run measured 0.1s.
- Failure law: mark read only after decision saved; model failure
  leaves item unread for retry; status-word decisions rejected by
  validation → escalate. Poison-item backoff + per-run cap owed.
- Scheduling: system cron at the seat's cadence, flock +
  `tools/cron_wrap.sh <name>` so Lyra gets exit/duration pulse.
  Disable (not delete) the framework job; reversible; crontab backup.
- Reference builds: `tools/meghan_heartbeat_code.py`,
  `tools/altair_heartbeat_code.py`, `tools/meghan_second_brain.py`
  (write path enforces source, read-back verifies, dedupes).

## Playbook 5 — debug/testing instrumentation

Brian's standing permission: debugging/testing pieces in seat code to
determine how fast steps perform and how well. Every step timed ms +
ok/fail + engine/tokens/confidence/error into
`successbrian_os.<seat>_step_timings` (meghan_/altair_ exist);
`--debug` prints live; `report` gives 7-day runs/avg/p95/failures.
Overhead: perf_counter calls + one batched insert. Improvement claims
cite the report. Measurement tables per seat are documented in the
seat skill — update that map whenever a table is added.

## Playbook 6 — Atlas projects, individual and prioritized

Dig findings do not live as one report. Register: parent
`proj:<seat>-optimization` (active) + one `proj:<slug>` node per
finding (planned), details jsonb {priority_rank, category,
confidence_pct, owner, parent, evidence, plan_state:"needs individual
plan", source}, `supports` edges child→parent (edges use node_key
text in from_node/to_node). Verify by read-back ordered by rank; check
for duplicates. Each project planned individually before execution —
no bundle execution. Precedents: Meghan 15 projects, Altair 10
(2026-12-10).

## Playbook 7 — seat skills

Every seat Spencer maintains gets a skill: canonical alpha
`agent-skills/<seat>/SKILL.md` + Spencer mirror
`~/workspace/custom-skills/<seat>/SKILL.md`, identical md5 verified.
Contents: who/seat rules, optimization program, timeout/root-cause
history, current coded machinery + routing + measured numbers,
measurement-tables map, known-wrong list, how Spencer works on them,
open items, key record ids. Machinery change → skill update both
copies + second-brain filing, same pass, no asking.

## Playbook 8 — second-brain filing

Research/build/dig documents land in `altair.second_brain` full text
same pass via `tools/second_brain.py` (long expiry for durable),
verified by read-back; never file workspace-side and ask whether to
push. Seat write-backs carry source='<seat>' through Python code,
never prose instructions. Era-stamp extracted/historical records;
wisdom retained permanently, designs re-derived.

## Process improvements (Brian yes, 2026-12-10)

Built in at 98% confidence:

- **Baseline gate:** no optimization ships without a measured baseline
  row first (seconds/tokens/counts in the relevant table). After-state
  compared against it; no baseline = no improvement claim.
- **Shadow before swap:** new coded path runs dry-run/manual first with
  `--debug`, output inspected, only then cron-swapped; old path
  disabled-not-deleted with crontab backup + rollback note in the
  commit/second-brain record.
- **Proving report scheduled at ship time:** every in-proving change
  gets a dated check-back (cycles completed, elapsed, failures, real
  judgments, Lyra verdicts) reported to Brian without him asking.
  Proven is earned by repeated real runs, then recorded.
- **Check-first:** the Lyra check that will judge a fix is registered
  or retargeted in the same pass as the fix, never after.
- **Skill-drift check:** seat skill vs live machinery compared during
  digs; a skill describing dead machinery is a finding, fixed same pass.
- **Exception-only reporting:** Brian hears failures, decisions, and
  proving verdicts — not routine pulses. Digests over drips.

Proposals below 98%, Brian rules individually: shared heartbeat
library module (one StepTimer/judge/route implementation for all
seats instead of per-seat copies); one unified step_timings table with
seat column; Sonic slot budget/accounting per seat with weekly job
inventory; decision-quality sampling + confidence calibration weekly;
Atlas project auto-link to PM steps; maintenance-vs-revenue time ratio
reported monthly with the pillar report.

## Access and safety notes

- Alpha: `~/workspace/ssh-alpha.sh` (Tailscale proxy to
  successbrian@k11-alpha). DB `ecosystem_central` via psql /
  `tools/sbos_common.py`.
- Do not widen seat DB roles (e.g. meghan_alpha) without Brian;
  code connects as successbrian through sbos_common.
- Credential defaults found in code: flag, never repeat values,
  rotation is its own project.
- Gamma is rented/shared: script-shaped asks only, verify everything.
- Contention is a fleet fact: measure engine slots
  (`curl :11439/slots`) before blaming a seat; seat jobs eating Sonic
  are a delete-category finding.
