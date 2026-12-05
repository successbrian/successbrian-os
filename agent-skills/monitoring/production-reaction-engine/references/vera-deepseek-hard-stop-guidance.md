# Vera Enricher DeepSeek Hard Stop Guidance

## Three DeepSeek Hard-Stop States

There are three distinct DeepSeek hard-stop states that all halt DeepSeek-funded enrichment:
1. **DEPROVISIONED** - No API key or billing account configured
2. **Negative balance** - Account exists but balance < $0 (triggers HTTP 402)
3. **HTTP 401** - API key invalid/expired (triggers HTTP 401)

All three states require manual intervention at `platform.deepseek.com/account` and make worker restarts ineffective.

## State 1: DEPROVISIONED (No Config/Account)

### Detection
```bash
/home/successbrian/scripts/check-deepseek-balance.sh
# Output: 
# [HH:MM:SS] DeepSeek deprovisioned - no balance config (expected)
# DEEPSEEK_STATUS=DEPROVISIONED
# DEEPSEEK_BALANCE=0
```

### Vera Enricher Specific Behavior
- **Process state**: `pgrep -f vera_enrich` shows worker process as RUNNING
- **Actual state**: Process alive but cannot authenticate (no credentials)
- **Alert trigger**: `vera_enricher.vera_throughput` drops far below target (e.g., 0.0 vs 100.0 target)
- **Common mistake**: Attempting to restart the worker via `restart_vera_worker()`

### Why Restarting Doesn't Help
When DeepSeek is DEPROVISIONED:
1. The vera_enrich worker process is already running
2. Restarting it (SIGHUP) only reloads the same process with no credentials
3. The restarted process will still encounter authentication errors when calling DeepSeek API
4. No useful work will be done post-restart until account is provisioned

### Correct Response Procedure
When you see a `vera_enricher.vera_throughput` alert:

1. **First verify DeepSeek status**:
   ```bash
   /home/successbrian/scripts/check-deepseek-balance.sh
   ```

2. **If DEPROVISIONED state confirmed**:
   - **DO NOT** run `restart_vera_worker()`
   - Escalate to Brian via successbrian_outbox with guidance for manual provisioning
   - **ONLY** actionable response: Manual account/API key creation at `platform.deepseek.com/account`

3. **After manual provisioning**:
   - Verify DeepSeek status returns to normal (has balance/config)
   - The vera_enrich worker will automatically resume processing (no restart needed)
   - Monitor `vera_enricher.vera_throughput` metric return to target levels

## State 2: Negative Balance (HTTP 402)

### Detection
- DeepSeek balance shows negative value (e.g., -$0.35)
- `check-deepseek-balance.sh` shows negative balance
- Outbox may show HTTP 402 errors

### Vera Enricher Specific Behavior
- **Process state**: `pgrep -f vera_enrich` shows worker process as RUNNING
- **Actual state**: Process alive but cannot authenticate (insufficient funds)
- **Alert trigger**: `vera_enricher.vera_throughput` drops far below target (e.g., 0.0 vs 100.0 target)
- **Common mistake**: Attempting to restart the worker via `restart_vera_worker()`

### Why Restarting Doesn't Help
When DeepSeek balance is negative:
1. The vera_enrich worker process is already running
2. Restarting it (SIGHUP) only reloads the same process with same empty/no API funds
3. The restarted process will still encounter HTTP 402 errors when calling DeepSeek API
4. No useful work will be done post-restart until balance is topped up

### Correct Response Procedure
When you see a `vera_enricher.vera_throughput` alert:

1. **First verify DeepSeek balance status**:
   ```bash
   /home/successbrian/scripts/check-deepseek-balance.sh
   # or check outbox for recent DeepSeek balance alerts
   grep -i deepseek /home/successbrian/.hermes/scripts/successbrian_outbox | tail -5
   ```

2. **If negative balance confirmed**:
   - **DO NOT** run `restart_vera_worker()`
   - The outbox will automatically show: "Auto-fix restart_vera_worker SKIPPED per skill guidance: process is running, restart will not resolve financial block"
   - **ONLY** actionable response: Manual top-up at `platform.deepseek.com/account`

3. **After manual top-up**:
   - Wait for balance to become positive
   - The vera_enrich worker will automatically resume processing (no restart needed)
   - Monitor `vera_enricher.vera_throughput` metric return to target levels

## State 3: HTTP 401 (Invalid/Expired Key)

### Detection
- Outbox shows HTTP 401 (auth_failed) errors from DeepSeek
- `check-deepseek-balance.sh` may show balance present but auth fails
- Recent outbox messages indicate key invalid/expired

### Vera Enricher Specific Behavior
- **Process state**: `pgrep -f vera_enrich` shows worker process as RUNNING
- **Actual state**: Process alive but cannot authenticate (invalid credentials)
- **Alert trigger**: `vera_enricher.vera_throughput` drops far below target (e.g., 0.0 vs 100.0 target)
- **Common mistake**: Attempting to restart the worker via `restart_vera_worker()` or just topping up balance

### Why Restarting/Topping Up Doesn't Help
When DeepSeek returns HTTP 401:
1. The vera_enrich worker process is already running
2. Restarting it (SIGHUP) only reloads the same process with same invalid key
3. Topping up balance won't fix an invalid/expired key
4. The restarted process will still encounter HTTP 401 errors when calling DeepSeek API
5. No useful work will be done post-restart until key is regenerated

### Correct Response Procedure
When you see a `vera_enricher.vera_throughput` alert:

1. **First verify DeepSeek auth status**:
   ```bash
   # Check outbox for HTTP 401 errors
   grep -i "401\|auth_failed" /home/successbrian/.hermes/scripts/successbrian_outbox | tail -5
   ```

2. **If HTTP 401 confirmed**:
   - **DO NOT** run `restart_vera_worker()` or top up balance
   - Escalate to Brian via successbrian_outbox with guidance for key regeneration
   - **ONLY** actionable response: Manual API key regeneration at `platform.deepseek.com/account`

3. **After manual key regeneration**:
   - Verify DeepSeek status returns to normal (valid key)
   - The vera_enrich worker will automatically resume processing (no restart needed)
   - Monitor `vera_enricher.vera_throughput` metric return to target levels

## Unified Verification Pattern

To confirm whether a vera_enricher alert is due to DeepSeek hard-stop vs. other issues:

```sql
-- Check for recent vera_enricher alerts with zero throughput
SELECT pa.triggered_at, pa.current_value, pa.threshold_value, pa.message
FROM production_alerts pa
WHERE pa.pipeline_name = 'vera_enricher'
  AND pa.metric_name = 'vera_throughput'
  AND pa.current_value = 0.0
  AND pa.triggered_at > NOW() - INTERVAL '4 hours'
ORDER BY pa.triggered_at DESC
LIMIT 5;

-- Check if vera_enrich process is running despite zero throughput
-- (if running + zero throughput + recent alert = likely DeepSeek hard-stop issue)
SELECT pid, etime, stat, cmd
FROM pg_stat_activity
WHERE cmd LIKE '%vera_enrich%' AND state != 'idle';
```

## Response Message Templates

Use these templates when escalating via successbrian_outbox:

### For DEPROVISIONED State:
```
PRODUCTION ALERT: {pipeline}.{metric} - DeepSeek DEPROVISIONED hard stop. No API key/config present. ALL DeepSeek-funded enrichment halts. Manual provisioning required at platform.deepseek.com/account. {worker} worker restart ineffective until DeepSeek restored.
```

### For Negative Balance State:
```
PRODUCTION ALERT: {pipeline}.{metric} - DeepSeek negative balance hard stop. Balance: ${balance}. ALL DeepSeek-funded enrichment halts. Manual top-up required at platform.deepseek.com/account. {worker} worker restart ineffective until balance restored.
```

### For HTTP 401 State:
```
PRODUCTION ALERT: {pipeline}.{metric} - DeepSeek HTTP 401 hard stop. API key invalid/expired. ALL DeepSeek-funded enrichment halts. Manual key regeneration required at platform.deepseek.com/account. {worker} worker restart ineffective until key regenerated.
```

Where:
- `{pipeline}` = pipeline name (e.g., vera_enricher)
- `{metric}` = metric name (e.g., vera_throughput)
- `{balance}` = current DeepSeek balance (if available)
- `{worker}` = worker name (e.g., vera_enrich)

## Important Notes

1. **Never auto-restart** vera_enrich worker during any DeepSeek hard-stop state
2. **Always verify** the specific hard-stop state before escalating
3. **Escalation content** should clearly state which of the three states is detected
4. **Worker resumption** happens automatically after manual intervention - no restart needed
5. **Monitor recovery** by checking vera_enricher.vera_throughput metric return to target

## Related Skills and References

- See `production-reaction-engine` skill for general DeepSeek hard stop guidance
- See `two-layer-cron-bug-pattern` skill for DeepSeek balance monitoring details
- See `references/lessons-learned-session-2026-09-04.md` in production-reaction-engine for DEPROVISIONED state context
- See `references/2026-09-06-vera-enricher-deepseek-hard-stop-procedure.md` for HTTP 401 state context
- See `deepseek_balance_watchdog.py` script for 402 error detection mechanism
- See `references/vera-deepseek-hard-stop-session-validation-sep5-2026.md` for validation examples