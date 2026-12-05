# Enrichment Service Monitor Run Validation — Sep 5, 2026 (18:35 UTC)

## Run Details
- **Script**: `enrichment_service_monitor.py --once`
- **Duration**: 11.2 seconds (18:35:22 → 18:35:33 UTC)
- **Restarts triggered**: 0
- **Task query timeouts**: 0 (partial-index fix confirmed)
- **Crash loops detected**: 0
- **Log file**: `/home/successbrian/logs/enrichment_service_monitor.log`

## Service Status (All Healthy)
| Service | Status | Auto-start |
|---------|--------|------------|
| vera_enricher.service | inactive | enabled |
| enrichment-monolith.service | active | — |
| msv-worker@1-3 | active | — |
| verified-msv-scraper@1-8 | active | — |
| msv-scraper@1-20 | active | — |
| msv-firefox@1-8 | active | — |

**vera_enricher**: inactive = idle by design. Pending `vera_enrich` tasks = 0 (verified via direct psql).

## DeepSeek Context
- **Balance**: -$0.35 (negative, hard stop confirmed)
- **Status**: auth_failed (HTTP 401 — API key `sk-276...ed97` returns Authentication Fails)
- **Fallback chain**: kilocode → Ollama (9 local models) — fully operational fleet-wide
- **Fleet-wide**: 0 deepseek-primary across all 11 profiles, 0 fallback violations
- **vera_enricher.vera_throughput = 0.0**: Expected during hard-stop — NOT a service failure

## What This Run Confirms
1. The Sep 5 partial-index fix (`idx_tasks_pending_vera`, `["vera_enrich"]` only) is working — no statement timeouts
2. The Sep 4→5 crash recovery is complete — all 36 services active/stable, boot auto-start re-enabled
3. The cron-timeout workaround (batch-restart + clean one-shot) was effective — post-recovery runs complete in 11s
4. vera_enricher is correctly NOT restarted during DeepSeek hard-stop (idle by design, 0 pending tasks)

## System Resources
- Disk: 62% (668G free)
- Load average: 45.62 (improved from 54.84)