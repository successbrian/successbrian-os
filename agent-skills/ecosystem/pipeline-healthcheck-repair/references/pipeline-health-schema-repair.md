# Pipeline Health Schema Repair — Escalation Pattern

**Trigger:** All 4 monitoring tables missing from `public` schema simultaneously: production_hourly, pipeline_throughput, pipeline_health, velocity_events.

**Confirmed:** Sep 17 2026 — tables missing across 6+ consecutive health checks (01:17–13:20 CDT). Root cause: schema degradation, not cron failure.

## Detection

```sql
SELECT table_name FROM information_schema.tables
WHERE table_schema='public'
AND table_name IN ('production_hourly','pipeline_throughput','pipeline_health','velocity_events');
-- If any return 0 rows → operate blind, escalate CRITICAL
```

## Escalation (when tables are missing)

1. **Log to monitoring_system_health** with status=CRITICAL, details include tables_missing array
2. **Escalate via knowledge_bridge** to meghan-alpha with full issue list
3. **Note:** velocity_aggregator.py may return "ran_ok" with all-zero streams — it cannot access live data
4. **Do NOT recreate tables individually** — missing tables simultaneously indicate systemic schema corruption requiring backup restoration

## Process Verification

When tables are confirmed missing, also verify:
- Vera enricher process status (may be running manual/unsupervised)
- Thatsthem scraper pool status
- Monitoring cron gap (stale entries accumulate rapidly)
- Velocity events staleness (may be 60+ days before table was dropped)

## Verification Script Pattern

After logging health check + escalation, verify writes landed via a standalone Python script under `/tmp/hermes-verify-*` using `tempfile.mkdtemp` for OS-safe temp paths. In the script, use `subprocess.run` with list args (NOT shell=True) to query `monitoring_system_health` in BOTH databases (different schemas!), `knowledge_bridge` (escalation delivered?), and target tables (recent snapshots). Report PASS/FAIL per check explicitly. Clean up temp files when done. This guarantees writes landed rather than trusting the DB insert return code alone.

See `scripts/pipeline-health-verify.sh` for a ready-made 9-point verification checklist.