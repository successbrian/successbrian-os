# MSV HUP → Auto-Restart Verification (Sep 19 17:35 CDT)

## Finding
`--fix-msv` sends HUP to 10 msv_scraper.py + 10 msv_worker.py PIDs via `kill -HUP`. All 20 processes died. Systemd auto-restarted all within minutes (52 total MSV processes, 10 new msv_worker.py processes at 17:34 CDT). Zero defunct processes.

## Why This Matters
MSV uses granular per-instance systemd units (`msv-scraper@1-20`, `msv-worker@1-10`, `msv-firefox@1-8`) with automatic restart policies. When HUP kills a process, systemd immediately respawns it. This makes `--fix-msv` destructive but self-healing — processes die but come back within minutes.

**Contrast with Vera**: `vera_enricher.service` is a single unit with `Restart=no` in some configs. HUP can kill Vera without systemd respawn, requiring `sudo -n systemctl restart vera_enricher.service` as the recovery path.

## Verification After --fix-msv
1. `ps aux | grep msv | grep -v grep | wc -l` → expect 50+ processes (was 52 after Sep 19 fix)
2. `systemctl list-units --type=service --state=running | grep -c msv` → expect 38+ units active
3. Wait 5 min, recheck `msv_pipeline.msv_enrich_throughput` metric (stale metric, may take 1-2 collection cycles to update)

## Key Distinction: MSV vs Vera Restart Reliability
| Aspect | MSV | Vera |
|--------|-----|------|
| Systemd pattern | Per-instance (@1-20, @1-10, @1-8) | Single unit |
| Auto-restart after HUP | YES (all instances respawn) | NO (Restart=no in some configs) |
| Recovery path | HUP → wait → verify | HUP → verify → if dead, `sudo -n systemctl restart` |
| Process count target | 50+ | 1-2 |

## Sep 19 17:35 CDT Evidence
- Before fix: 14+ msv_scraper_v3.py, msv_scraper_firefox.py, 10 msv_worker.py, wildcard_worker.py processes running
- HUP executed: 10 scraper PIDs + 10 worker PIDs (all killed)
- After fix: 52 MSV processes running, 10 new workers at 17:34, 0 defunct
- Vera simultaneously: systemd service exited gracefully at 17:34 after 5 cycles (by design), standalone PID 64249 still running
