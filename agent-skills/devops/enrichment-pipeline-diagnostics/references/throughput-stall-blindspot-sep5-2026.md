# Credit-Gated Throughput Stall — DeepSeek Negative Balance (Sep 5, 2026)

## Session Summary

**Triggered by**: `enrichment-service-monitor` skill invocation (`enrichment_service_monitor.py --once`)  
**Date**: Sep 5, 2026, 01:16–01:18 CDT  
**Result**: Monitor exit 0, all 64 services healthy, zero restarts. But pipeline throughput was zero for enrichment tasks.

## Service Status Snapshot (01:16–01:18 CDT)

| Service | systemctl is-active | Monitor Verdict |
|---------|----------------------|-----------------|
| vera_enricher | inactive | By design — exited Sep 3 after "Queue exhausted after 5 cycles." 0 pending vera_enrich/vera tasks. |
| enrichment-monolith | active | Healthy — Cycle 928 completed (234.7s), holehe generating 3–10 tasks/cycle, "MSV stuck: False" |
| msv-worker@1-3 | active | Healthy. |
| verified-msv-scraper@1-8 | active | All healthy. |
| msv-scraper@1-20 | active | All healthy. |
| msv-firefox@1-4 | active | Running. |
| msv-firefox@5-8 | inactive | By design — no pending msv_scraper collection tasks. |

**Total restart actions**: 0  
**Total warnings/errors**: 0

## The Hidden Problem: Throughput Stall

Despite all services reporting healthy, the enrichment pipeline was stalled:

```sql
-- Processing state (who is actually working?)
SELECT task_type, COUNT(*) FROM people.tasks WHERE status='processing' GROUP BY 1;
-- Result: only msv_lookup = 25, ALL other types = 0

-- Pending backlog (growing, not draining)
SELECT task_type, COUNT(*) FROM people.tasks WHERE status='pending' GROUP BY 1 ORDER BY 2 DESC;
-- enrich:          1,813,710
-- verified_msv_enrich: 1,536,533
-- msv_lookup:      1,196,592
-- tt_enrich:         860,231
-- connection_enrich:   451,874
-- msv_enrich:        431,044
-- holehe_enrich:     422,240
-- ...
```

**Only 25 tasks in `processing`** (all `msv_lookup`, handled by msv-scraper-1/2/3 workers). Zero enrichment tasks in processing — the workers are active but not consuming enrichment tasks.

## Root Cause Chain

1. **DeepSeek balance negative** (−$0.35, per SOUL.md 24h learnings, Sep 4 22:40 UTC)
2. `is_available=false` is a confirmed hard stop for enrichment (not a forecast)
3. DeepSeek-funded enrichment workers (vera_enricher, holehe workers, enrichment-monolith's enrichment stage) cannot call the DeepSeek API
4. Tasks queue but are never processed → massive backlogs accumulate
5. `enrich` task type (1.8M pending) is the primary victim — these are DeepSeek-dependent enrichment tasks
6. Monitor can't see this — services are "active" from systemd's perspective

## DeepSeek Watchdog Evidence

The `deepseek_balance_watchdog.py` (at `/home/successbrian/.hermes/scripts/`) monitors for HTTP 402 cascades:
- 207 knowledge_bridge messages about DeepSeek/402/balance as of Sep 4 21:44
- Lyra alert (Sep 4 21:44): "DEEPSEEK BALANCE: $1.39 critical — flag for Brian attention; cannot sustain current burn"
- Balance check script at `/home/successbrian/.hermes/profiles/real-estate-lead/scripts/check-deepseek-balance.sh` reads key from `real-estate-lead/.env`
- Automated balance checks via CloudFront are blocked — manual top-up at platform.deepseek.com/account required

## Monitor Blind Spot

The `enrichment_service_monitor.py` `should_restart_service()` function:
- Checks `systemctl is-active` (all services: active or inactive-by-design) ✓
- Checks process count via `pgrep` (all active services have >0 processes) ✓
- **Does NOT** check task-processing throughput (explicitly conservative: "not auto-restart based on queue size alone")
- **Does NOT** check DeepSeek balance or credit-gate status

This is correct behavior (avoids false-positive restarts), but the blind spot means throughput stalls from credit gates go undetected by the service monitor.

## Diagnostic Queries for Future Sessions

```sql
-- 1. Check if enrichment tasks are actually being processed
SELECT task_type, COUNT(*) FROM people.tasks
WHERE status='processing' AND task_type IN ('enrich','vera_enrich','holehe_enrich','msv_enrich','verified_msv_enrich')
GROUP BY 1;
-- If all = 0, pipeline is stalled

-- 2. Check actual DB writes (ground truth) vs task completions
SELECT 'people' as table, COUNT(*) as writes_last_hour
FROM people_unified.people.people WHERE created_date > NOW() - INTERVAL '1 hour'
UNION ALL
SELECT 'emails' as table, COUNT(*)
FROM people_unified.people.emails WHERE created_at > NOW() - INTERVAL '1 hour';

-- 3. Check DeepSeek-dependent task backlogs
SELECT task_type, COUNT(*) as pending
FROM people.tasks WHERE status='pending' AND task_type IN ('enrich','vera_enrich','holehe_enrich')
ORDER BY 2 DESC;
```

## Fix Applied / Needed

- **Not applicable to service monitor** — all services are healthy
- **DeepSeek balance top-up** required at platform.deepseek.com/account (manual, automated checks blocked)
- Once balance restored, restart the gated consumer (`systemctl restart enrichment-monolith.service` or specific workers)
- Then run `enrichment_service_monitor.py --once` to confirm services pick up the backlog

## Resolution (Sep 5, 21:37 CDT) — Deprovisioning, Not Top-Up

The actual resolution was **not** a DeepSeek balance top-up. By the evening of Sep 5, DeepSeek was **fully deprovisioned** from the ecosystem:

- `deepseek_balance_monitor.py` → `[ERROR] No DEEPSEEK_API_KEY in .env`
- `verify_deepseek_and_finalize.py` → `✅ No DeepSeek in any fallback_providers chain`
- DeepSeek removed from **all** LLM provider/fallback chains across all profiles

**Enrichment now runs exclusively on free providers**: `kilo-auto/free`, `nvidia/nemotron-3.5-lightning:free`, `minimax/minimax-m3:free`. The free fallback chain (verified Aug 30) absorbed the entire load once DeepSeek was removed. No balance top-up was needed — the key was simply deprovisioned and the circuit switched to free providers permanently.

**Diagnostic pattern for future sessions**: When the service monitor reports all-green but enrichment throughput is zero, check DeepSeek status via:
1. `python3 ~/.hermes/profiles/altair/scripts/deepseek_balance_monitor.py` — detects missing/negative key
2. `python3 ~/.hermes/profiles/altair/scripts/verify_deepseek_and_finalize.py` — confirms DeepSeek removal from all fallback chains
3. `grep -rn deepseek ~/.hermes/profiles/*/  --include=".env"` — scans all profile .env files for the key

**Key distinction**: The morning incident (01:16) was a *negative balance* (−$0.35) where top-up was the immediate fix. By evening (21:37), the resolution had evolved to *complete deprovisioning* — the key was removed entirely and DeepSeek was stripped from all provider chains. The `enrich` task backlog (1.8M pending in the morning) was being drained by the free-provider chain by evening, processed through vera_enricher and holehe workers on fallback models.

## Key Takeaway

> Service health ≠ pipeline health. The service monitor confirms systemd units are alive, but cannot detect credit-gated stalls where workers are active but blocked on API calls. Always cross-check service health against DB write metrics, not just task-generation logs.