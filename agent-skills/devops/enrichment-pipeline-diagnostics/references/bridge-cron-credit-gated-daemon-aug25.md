# Bridge cron 0-items + credit-gated qwen daemon (Aug 25, 2026)

## Trigger
Cron job prompt: *"Run the bridge script to move searxng_raw.routed_to_36 items to
people.tasks as qwen3.6_task"*.
- Script: `~/.hermes/scripts/bridge_routed_to_tasks.py`
- Expected: drain `searxng_raw WHERE status='routed_to_36'` into `people.tasks.task_type='qwen3.6_task'`.
- Observed: `Found 0 routed_to_36 items to bridge` → 0 bridged.

## Why it was 0 (retired label, not a real backlog)

searxng_raw status distribution (live, `people_unified`, 20:04 UTC Aug 25):

| status | count |
|---|---|
| done | 449297 |
| failed | 9303 |
| triage_skipped | 115 |
| cancelled | 99 |
| **bridged_to_tasks** | 62 |
| triage_skip | 57 |
| too_short | 15 |
| triaged_no_person | 11 |
| error | 1 |

`routed_to_36` does **not** appear — the label is retired. The 62 `bridged_to_tasks` rows are
remnants of *prior* bridge runs; their raw IDs (459023, 459005, 458972, 458688, 458649, ...) map
to existing `qwen3.6_task` rows (54 confirmed via the producer→consumer join below), proving the
bridge logic previously worked and the empty run is genuinely "nothing new."

## Live flow now (post-deprecation)
- `searxng_name_resolver.py --convert` — cron `30 3 * * *`; writes `done` on `searxng_raw`.
- `searxng-results-bridge.service` (systemd, **active/running**) — converts `done` → `people.tasks`.
- `bridge_routed_to_tasks.py` is effectively **dead code**: its only source status (`routed_to_36`)
  no longer receives rows. Re-running it will always report 0.
- Stale references to the ghost label still live in:
  `jobs.json.bak*`, `searxng-pipeline/collaboration_monitor.py`,
  `searxng-pipeline/monitor_cron_status.py`, `a2a_report_20260627.md`.

## The real blocker: consumer daemon is 402-gated, not crashed

After the bridge writes `qwen3.6_task` rows, `qwen36_batch_daemon.py` / `qwen_task_daemon.py`
should consume them. Observed dead:
- `pgrep -af "qwen36_batch_daemon|qwen_task_daemon"` → **no match**
- no systemd unit for it
- `people.tasks qwen3.6_task done(2h) = 0`, pending = 105 (accumulating)
- `pipeline-healthcheck.service` = **inactive (dead)** — its unit description states:
  *"Pipeline Watchdog — keeps searxng_processor + qwen daemons alive, auto-relaunches
  qwen_task_daemon when Kilo gateway credits restored (402 gate)."*

Root cause: DeepSeek balance hit $0 → 402s on `vera-gemini-worker` (04:27 Day 8),
`vera-enrich-cycle-001` (04:00), `vera-a2a-poll` (04:15), and 5 oliabo crons (23:55). The
healthcheck's credit-gate never spawned the daemon. Balance was restored to **$88.70**
(`deepseek_balance_watchdog.py`), but the healthcheck's recheck window had already passed before
the restore, so the gate stayed closed and the daemon was **never launched** — not killed.

## Verify a bridge's prior work (producer→consumer join)
```sql
SELECT r.id AS raw_id, r.query, r.status,
       EXISTS(SELECT 1 FROM people.tasks t
              WHERE t.notes LIKE ('%raw #'||r.id||'%')
                AND t.task_type = 'qwen3.6_task') AS has_qwen36_task
FROM searxng_raw r
WHERE r.status='bridged_to_tasks'
ORDER BY r.id DESC LIMIT 5;
```

## Recovery
1. Restore/fill the gated resource (DeepSeek balance already at $88.70).
2. `systemctl restart pipeline-healthcheck.service` — let it re-evaluate the credit gate and
   relaunch `qwen_task_daemon` through its own logic. Do **not** hand-start the daemon; that
   collides with the healthcheck's relaunch logic and can cause duplicate-launch flapping.
3. Verify by *production*: `pgrep -f qwen36_batch_daemon` appears **and**
   `people.tasks qwen3.6_task done(2h)` rises — not merely "service is active."
