# Huddle Daily-Cycle Verification

Use this reference when running or auditing `daily_cycle.py`. It captures the durable verification pattern, not a one-off incident narrative.

## 1. Preflight

Run the one-shot preflight before starting a cycle:

```bash
python3 /home/successbrian/.hermes/profiles/altair/skills/systems/huddle-cycle-operations/references/daily_cycle_preflight_check.py
```

Require all six checks to pass:

1. No stuck `active` sessions with `rounds_total=0`.
2. No concurrent `daily_cycle.py` process.
3. All 13 huddle tables exist in `ecosystem_central`.
4. Expected local VP profiles exist; Gamma-node agents such as `meghan-alpha` are intentionally absent.
5. Root disk usage is below 85%.
6. A2A hub responds and has at least 10 registered agents.

If stale sessions are present, first prove there is no live cycle process. Then remove only sessions that are `active` and have `rounds_total=0`, in foreign-key order:

```sql
DELETE FROM public.huddle_followups
WHERE source_huddle_id IN (SELECT id FROM public.huddle_sessions WHERE status='active' AND rounds_total=0);
DELETE FROM public.huddle_agreements
WHERE session_id IN (SELECT id FROM public.huddle_sessions WHERE status='active' AND rounds_total=0);
DELETE FROM public.huddle_tasks
WHERE session_id IN (SELECT id FROM public.huddle_sessions WHERE status='active' AND rounds_total=0);
DELETE FROM public.huddle_messages
WHERE session_id IN (SELECT id FROM public.huddle_sessions WHERE status='active' AND rounds_total=0);
DELETE FROM public.huddle_sessions
WHERE status='active' AND rounds_total=0;
```

Never delete an active session that has rounds/messages without first establishing that no live writer is using it.

## 2. Run and monitor

Run in the background; do not use a foreground terminal for a full cycle:

```bash
cd /home/successbrian/.hermes/profiles/altair/skills/huddle-management-system/scripts
python3 daily_cycle.py
```

Poll the process manually. The report is written to `/tmp/huddle_daily_cycle_YYYYMMDD_HHMM.txt`. A zero process exit code alone is not sufficient evidence of a complete cycle.

## 3. Acceptance checks

Compare Phase 2 targets with completed database sessions. For every target, require a matching `huddle_sessions` row with `status='completed'` and `rounds_total=3`. Confirm there are no remaining `active` sessions after the run.

Inspect `huddle_messages` for each completed session. Reject a mechanically completed session as a substantive no-op if content contains `[timeout]`, `[huddle-turn-blocked`, or equivalent provider-initialization failure.

Verify the post-huddle side effects:

- Both participant `memories/MEMORY.md` files were updated.
- `knowledge_bridge` received the huddle outcome for the participants and fleet-wide `all` target.
- `agent_dreams` contains an entry for each participant.
- `huddle_followups` contains the detected pending follow-ups.
- If the cycle only identifies an ecosystem-service opportunity, say “identified/logged” unless an `ecosystem_services` row was actually inserted.

A report saying `Daily Cycle Complete` is not enough if Phase 2 listed targets that lack completed sessions.

## 4. Focused behavior verification

For a code change to the target cap or loop, use an isolated ad-hoc probe rather than claiming a canonical suite passed:

1. Create the probe under `/tmp` with a `hermes-verify-` prefix.
2. Import the real module with `importlib`.
3. Monkeypatch scan, agenda, DB connection, profile-directory, and `run_huddle` dependencies.
4. Supply four targets and assert exactly the first three are invoked and the fourth is skipped.
5. Assert the report contains all three executed huddles and the completion marker.
6. Delete the temporary probe and report.

Report this explicitly as an ad-hoc focused behavior check, not as full-suite green.

## 5. Reporting semantics

- `Found 0 upgrade potentials` means the scan found no threshold-triggering infrastructure issue; it does not mean there is no agenda work.
- Pending high-priority requests are follow-up work, not automatically critical incidents.
- If a cron contract is critical-only and no critical issue exists, use `[SILENT]`; otherwise report the actual agenda and completed huddles.
- If more than three local targets exist, report the skipped targets rather than implying the full agenda was executed.
