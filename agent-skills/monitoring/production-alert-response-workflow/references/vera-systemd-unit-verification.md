# Vera systemd unit and process management (Sep 20 2026)

## Actual systemd units

The Vera pipeline is managed by **two** distinct units — do not assume `vera_enricher.service` exists:

| Unit | What it manages | Observed state |
|------|-----------------|----------------|
| `hermes-gateway-vera.service` | The Hermes Vera gateway (`python -m hermes_cli.main gateway run --replace`) | Running (PID 7150, started 2026-09-18 20:22:33 CDT) |
| `enrichment-worker.service` | The enrichment worker daemon (`/home/people_enricher/workers/enrichment_worker.py`) + spawned holehe processes | Running (PID 62209) |
| `people-enricher.service` / `people-enricher@N` | SearXNG enrichment daemons | Running |
| (none) | `vera_enricher.py` direct processes | Spawned by gateway/supervisor, NOT managed directly by systemd |

**Key lesson:** `pgrep -f "vera_enrich"` finds the `vera_enricher.py` workers, but the systemd unit that owns the Vera pipeline is `hermes-gateway-vera.service`. When `restart_vera_worker()` sends SIGHUP to a `vera_enricher.py` PID, the process may die and be auto-restarted by a supervisor (observed: PID 29759 HUP'd → PID 53650 started at 07:23 with identical CLI args). If no replacement appears, restart the gateway unit:

```bash
systemctl restart hermes-gateway-vera.service
```

## Verification pattern

After any Vera restart/HUP, verify BOTH layers:

```bash
systemctl is-active hermes-gateway-vera.service
ps aux | grep -f "vera_enricher.py" | grep -v grep
psql -h /var/run/postgresql -U successbrian -d people_unified -c "SELECT count(*) FROM people.tasks WHERE task_type = 'vera_enrich' AND status IN ('in_progress','completed','done') AND updated_at > NOW() - INTERVAL '1 hour' GROUP BY status;"
```

- Gateway active + no vera_enricher process = broken (escalate)
- Gateway active + vera_enricher process + 0 pending tasks = healthy but idle (upstream task creation is the blocker)
- Gateway active + vera_enricher running + pending tasks > 0 = worker processing (throughput should resume)

## Observed session details (Sep 20 2026, 07:11-07:24 CDT)

- Pre-run output showed HUP sent to PIDs 7740 and 24483 (historical, prior session)
- Current vera_enricher PID at session start: 29759 (CLI: `--seed-limit 50 --batch 5 --max-queries 4 --sleep 300`)
- HUP sent to PID 29759 during this session → process exited
- New vera_enricher PID 53650 appeared at 07:23 (auto-restarted by supervisor, same CLI args)
- `people_unified.people.tasks`: vera_enrich had 598,789 completed, 95,722 cancelled, 13,992 not_found, 1 done — 0 in_progress at the moment of verification
- `hermes-gateway-vera.service` was already active (PID 7150, running since Sep 18) — the gateway itself was not the problem
- The `--dry-run` of production_reactions.py returned "No active alerts to react to" because all 6 alerts were acknowledged (acknowledged=true, resolved=false) — the pre-run output's listed fixes were historical

## Do NOT do

- Do not assume `vera_enricher.service` exists — the active unit is `hermes-gateway-vera.service`
- Do not assume HUP = recovery — always verify with `pgrep -f vera_enrich` and check pending task count
- Do not assume gateway active = Vera working — verify pending tasks and throughput via DB queries
- Do not execute `production_reactions.py --fix-vera` without first checking if there are pending vera_enrich tasks (0 pending = idle, not stuck)