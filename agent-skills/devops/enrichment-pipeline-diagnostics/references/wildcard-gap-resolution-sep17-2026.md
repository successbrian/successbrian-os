# Wildcard Worker Coverage Gap — RESOLVED Sep 17-18, 2026

## Original Gap (Sep 16)
`enrichment_service_monitor.py` SERVICES list hardcoded `wildcard-worker@1` through `wildcard-worker@8` only. `wildcard-worker@BBB-Enrichment` (loaded, disabled) and `wildcard-worker@pricing` were invisible to the monitor — a real failure would not trigger detection or auto-restart.

## Resolution (Sep 17-18)
**Two fixes applied and verified:**
1. **SERVICES list expanded**: `wildcard-worker@BBB` and `wildcard-worker@pricing` added to `enrichment_service_monitor.py` SERVICES list (confirmed in script, 82 total entries as of Sep 18).
2. **wildcard_worker.py string ID fix**: Line 662 did `int(args[i+1])` which crashed on string IDs (BBB/pricing). Patched to `try: int() except ValueError: keep string`. All 4 services (wildcard-worker@BBB, @pricing, verified-msv-scraper@9, @10) restarted successfully after fix.

**Verification (Sep 18 11:54 CDT)**: All 14 wildcard-worker instances active (including BBB, pricing). Monitor completes in ~4s with zero restarts.

## Remaining Risk
The general pattern still applies: arbitrary wildcard-worker instance names (e.g., `wildcard-worker@BBB-Enrichment`, `wildcard-worker@DD`, `wildcard-worker@EE`) not enumerated in SERVICES list remain invisible. See `enrichment-health-patterns` Phantom Service Diagnostic (Sep 18) for the 4-state diagnostic flow.

**Mitigation**: Run `python3 scripts/verify-services-coverage.py` (in `enrichment-pipeline-diagnostics` skill) daily. Cross-check `systemctl list-units --type=service --state=inactive` for unexpected gaps.
