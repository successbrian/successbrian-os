# Sep 6 2026 Enrichment Service Monitor Observations

## Summary
Observations from running enrichment-service-monitor on 2026-09-06:
- DeepSeek balance NEGATIVE ($-0.35) - confirmed hard stop for all DeepSeek-funded enrichment
- DB contention from long-running oliabo queries causing MSV scraper crash-looping  
- holehe-enricher.service inactive with 420K+ pending tasks
- enrichment-service-monitor timer working correctly, catching intermittent crashes

## Detailed Findings

### 1. DeepSeek Negative Balance Hard Stop
- **Evidence**: `check-deepseek-balance.sh` returned `{"balance\":-0.35,\"status\":\"negative\",\"action_required\":\"manual_topup_at_platform.deepseek.com/account\",\"note\":\"DeepSeek key revoked, enrichment halted\"}`
- **Impact**: ALL DeepSeek-funded enrichment halted
- **vera_enricher behavior**: Shows inactive (dead) with 0 pending vera_enrich tasks - correctly identified as inactive-by-design by monitor
- **Critical Insight**: Do NOT restart vera_enricher when balance negative - it will encounter same auth failure immediately

### 2. DB Contention from Long-Running Oliabo Queries
- **Evidence**: 
  - verified-msv-scraper@6 crashed twice: 
    - 11:40:58: `psycopg2.OperationalError: server closed the connection unexpectedly`
    - 11:43:36: Same error after auto-restart
  - Active PostgreSQL connections: 78+ (abnormally high)
  - Long-running oliabo queries identified via `pg_stat_activity`:
    - PID 45890: 11+ hour zombie query (`SELECT DISTINCT city FROM people.people WHERE state='CA' AND city LIKE 'fresno%'`)
    - Multiple oliabo `WITH candidates AS` queries running 14-25 minutes
- **Impact**: Intermittent crash-looping in MSV scraper services
- **Monitor Response**: Correctly detected and restarted crashed services (e.g., restarted verified-msv-scraper@1 at 11:45:47)

### 3. holehe-enricher.service Inactive with Backlog
- **Evidence**:
  - holehe-enricher.service: inactive (dead)
  - Pending holehe_enrich tasks: 420,382
  - enrichment-monolith.service: active and cycling normally
- **Impact**: 420K+ holehe enrichment tasks queued but not processed
- **Required Action**: Investigate why holehe worker is not running

### 4. enrichment-service-monitor Timer Functionality
- **Evidence**:
  - Timer enabled and active: `systemctl is-enabled enrichment-service-monitor.timer` → enabled
  - Monitor runs every 5 minutes: NEXT trigger Sun 2026-09-06 11:50:00 CDT
  - Successfully runs in 15-22 seconds when healthy
  - Catches and restarts intermittently crashing services
- **Validation**: Monitor runs at 11:42:00, 11:44:53, 11:45:45 detected and responded to service crashes

## Recommended Actions
1. **IMMEDIATE**: Top up DeepSeek account at platform.deepseek.com/account to unblock enrichment
2. **HIGH**: Kill long-running oliabo queries (especially PID 45890) to relieve DB contention
3. **HIGH**: Investigate holehe-enricher.service failure - check logs, dependencies, configuration
4. **MAINTAIN**: enrichment-service-monitor timer is working correctly - no action needed

## Related Skills and References
- See `enrichment-service-monitor` skill for core monitoring logic
- See `deepseek-standing-order` for DeepSeek API key ownership and usage rules
- See `two-layer-cron-bug-pattern` for monitoring best practices and cron timeout avoidance
- See `enrichment-service-monitor-cron-usage` for cron one-shot mode details