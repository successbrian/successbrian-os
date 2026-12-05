> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Deterministic-First Routing — architecture reference

Brian directive (2026-09-29): "CODE (python) the most common things our
ecosystem does" so we stop spending Penny/Morpheus/DeepSeek-150B on repetitive
work and reserve AI for genuinely novel reasoning.

## Why

DeepSeek-150B runs CPU-bound at ~0.5 tok/s on Alpha. The 24/7 goal loop was
spending 3+ DeepSeek calls per goal (plan ~400 tok, synthesize ~800 tok,
check_brian_issue ~200 tok) = ~45 min/goal, so every goal timed out at 60 min.
Most of those goals were deterministic operations (disk usage, cron-failure
diagnosis, WHOIS, service-stall check) that a Python function answers in
seconds.

## Architecture

`~/bin/common_ops.py` is a route-first layer. Three functions:

- `match(title, description="")` -> op_name | None — PURE REGEX over
  `f"{title} {description}"`. No execution, no subprocess, no side effects.
  Used for cheap classification (and by `route()`).
- `run(name, title="", description="")` -> result dict — finds the op in the
  registry, executes it, returns `{op, summary, response, needs_brian,
  reason?}`. Errors are caught and returned as `needs_brian=True` (escalate,
  never crash the loop).
- `route(title, description="")` -> result dict | None — `match` then `run`.

Registry `OPS` is a list of `(op_name, compiled_regex, executor)` triples;
ORDER MATTERS (first match wins). Each executor is pure-deterministic:
subprocess (`systemctl`/`journalctl`/`du`/`whois`), SQL read, or file read.

## The ops (as of 2026-09-29)

| op | regex trigger | does |
|----|--------------|------|
| verify_service | `verif… <svc> is active` | `systemctl is-active` + recent `journalctl` -> active/logging |
| analyze_stall | `analysis/root cause … <svc> stall` | `systemctl status` + 1h error logs -> root cause |
| restart_service | `restart <svc>` | restart ONLY if stalled (not active); escalate unknown unit / failed restart |
| disk_usage | `disk usage/space/cleanup` | `df -h /` + bounded `timeout 60 du -sh /home/* /var/log …` |
| whois | `check/recover/… <domain.tld>` | `whois` grep registrar/expiry/status/nameserver |
| cron_failures | `failed cron / cron fail / cron errored` | read jobs.json, group `last_status=error` by substring cause |
| queue_health | `task queue / queue health / stale tasks` | `successbrian_os.tasks` status counts + stale >2h |
| self_check | `self-check / health check (me/self/altair)` | `systemctl is-active altair-goal-loop.service` |

## Integration (goal loop)

`~/bin/altair_goal_loop.py` `main()` loop, right after the
`needs_stronger_llm` check and BEFORE `set_status(... in_progress)` + DeepSeek:

```python
if run_deterministic(goal):
    time.sleep(5)
    continue
```

`run_deterministic(goal)` calls `cop.route(title, description)`, and on a hit
writes `results/<id>.md` (with `Method: deterministic Python (no AI)`),
updates the response pane, marks the goal `done` (or `needs_brian`), and
emits. Proven: 4 goals that had been `blocked` (timed out) completed in
seconds after resetting them to `pending`.

## The escaping pitfall (bit me twice)

`patch` and `write_file` mangle literal backslashes in `new_string`/content.
An f-string written as `f"Disk:\n{root}"` can silently become a literal
backslash-n in the output (detected via `repr(s)` showing `\\n`).

Bulletproof pattern for multi-line strings in these tools:
```python
summary = chr(10).join(["Disk:", root, "", "Top consumers:", top])
```
Verify with `chr(10) in s` (real newlines present) and
`(chr(92)+"n") in s` (no stray literal backslash-n). `chr(10)`/`chr(92)`
avoid the ambiguity entirely.

## Cron-failure diagnosis detail

The "53 failed cron jobs" were actually 62, and the cause is NOT in crontab
or systemd timers — it's in the Hermes cron store:
- `~/.hermes/profiles/altair/cron/jobs.json` — `{"jobs": [...], "updated_at"}`;
  each job has `name`, `enabled`, `state`, `paused_reason`, `last_status`
  (`ok`/`error`/None), `last_error`, `model`/`provider` snapshots.
- `~/.hermes/profiles/altair/cron/executions.db` — SQLite `executions` table
  (job_id, status, error, timestamps).

Group `last_error` by substring category (check order matters):
1. "script not found" -> missing/moved scripts
2. "config drifted" / "unintended spend" -> provider/model drift (jobs pinned
   to a provider that changed, e.g. deepseek->custom/morpheus after the
   KiloCode gateway decommissioned 2026-09-27)
3. "no_agent=true but no script" -> misconfigured
4. "no delivery target" -> delivery misconfigured
5. "kilocode" / "gateway decommissioned" -> KiloCode decommission
6. "script exited with code" -> runtime non-zero exit (script exists, crashes)
7. "resolves outside" -> script path blocked by safety guard

## Service-stall V/H/A pattern (dominant, ~20k tasks)

The single most common ecosystem task is the triplet, all in
`successbrian_os.tasks` assigned to `sbos-worker-1`:
- `Verification: Confirm <svc> is active and logging`
- `Analysis: Determine root cause of <svc> stall`
- `Action: Restart <svc> or escalate if unsafe`

These are 100% deterministic. `resolve_service(name)` maps a short name to a
systemd unit (exact `is-active` first, then `list-unit-files | grep`).
`op_restart_service` only restarts a CONFIRMED-stalled (not active) service,
and escalates on unknown unit or failed restart — never disrupts a running
pipeline.

## Next (not yet done)

Extend the same route-first gate into the sbos-worker path (the ~20k V/H/A
tasks), and route the middle tier (needs a *little* LLM but not DeepSeek) to
the fastest local model (Penny-8B) instead of 150B.
