# Sep 19 19:11 CDT Monitor Cycle — Vera Enricher Idle Loop

## Context
One-shot monitor run (`enrichment_service_monitor.py --once`) during the known idle-by-design cycle where `vera_enricher.service` was gracefully exiting every ~5 minutes.

## Timeline
| Time (CDT) | Event |
|------------|-------|
| 19:00:58 | Monitor restarts vera_enricher (was inactive after 5-cycle exit) |
| 19:00:58 | reset-failed + start successful, 3 processes |
| 19:05:00 | Vera_enricher exits: "Queue exhausted after 5 cycles, 0 enriched" |
| 19:05:00 | Monitor restarts, 3 processes |
| 19:07:13 | Monitor run: all services active, no restarts (~5s) |
| 19:09:01 | Vera_enricher exits: "Queue exhausted after 5 cycles, 0 enriched" |
| 19:09:02 | Systemd: "Deactivated successfully" |
| 19:10:02 | Monitor restarts vera_enricher, 3 processes |
| **19:11:34** | **This run: all 25 monitored services ACTIVE, 0 restarts, ~5s** |

## Key Observations
- Vera_enricher exits after exactly 5 cycles with 0 enriched records — by design
- Monitor correctly identified idle state in 3 of 4 cycles
- 5-minute timer interval is well-aligned with the 5-cycle+sleep exit pattern

## Running Processes at 19:11
- PID 36107: `--max-queries 4 --sleep 300` (user session, PPID=1) — MISMATCHED parameters
- PID 64901: `--max-queries 10 --sleep 60` (systemd unit) — CANONICAL parameters

## Action Items
- PID 36107 should be terminated (mismatched parameters vs systemd ExecStart)
- Upstream vera_enrich task queue empty — pipeline not feeding worker
