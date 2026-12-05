# Sep 16 2026 — Dual-Configuration Vera Enricher

## Context
During the 18:15 CDT enrichment-service-monitor run, a standalone `vera_enricher.py` process (PID 39582) was found running alongside the systemd-managed `vera_enricher.service`.

## Two Concurrent Processes

| Property | Systemd Service | Standalone Process |
|---|---|---|
| PID | — (exited gracefully at 18:05) | 39582 |
| Command | `--seed-limit 50 --batch 5 --max-queries 10 --sleep 60` | `--seed-limit 50 --batch 5 --max-queries 4 --sleep 300` |
| Database | leads_db | people_unified (via PG_CONN env var) |
| Status | inactive (Queue exhausted after 8 cycles) | Active, sleeping 300s |
| Started | Systemd-managed | Outside systemd (manual/orphaned) |

## Key Observations
- The systemd service exited gracefully after processing all pending tasks ("Queue exhausted after 8 cycles, exiting gracefully")
- The standalone process continued running independently with a different throughput profile (sleep=300 vs 60, max-queries=4 vs 10)
- Both processes connect to DIFFERENT databases — no direct conflict on data, but both touch the same enrichment pipeline concepts
- No lock contention observed, but risk exists if both processes target overlapping data

## Action Item
If `vera_enricher.service` is inactive but enrichment seems to be happening, check `ps aux | grep vera_enricher` for standalone processes before restarting. Verify which DB each process connects to ensure they're not duplicating work.
