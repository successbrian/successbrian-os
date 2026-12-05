# Deal Hunter HTTP 429 Recurrence — 2026-09-02

## Incident Summary
- **deal_hunter.py** exiting with HTTP 429 (Too Many Requests)
- **Log location**: `/home/dealsdesk/logs/deal_hunter.log`
- **Error observed**: `urllib.error.HTTPError: HTTP Error 429: Too Many Requests`
- **Exit time**: 2026-09-02T12:00:33-05:00 (EXIT: 1)
- **Pipeline impact**: 0 new eBay finds stored today (last write: Sept 1 08:05)
- **Outbox impact**: 0 new dealsdesk agent entries in last 24h

## Root Cause
The exponential backoff fix applied on 2026-08-29 appears to have been insufficient for current eBay API rate limits, or the script is exiting before the retry logic can be applied (possibly failing at connection establishment rather than during request).

## Diagnosis Performed
1. **Log analysis**: 
   ```bash
   tail -50 /home/dealsdesk/logs/deal_hunter.log
   ```
   Showed the process exiting immediately after the HTTP 429 error without retry attempts.

2. **Process check**:
   ```bash
   ps aux | grep deal_hunter | grep -v grep
   ```
   Confirmed no deal_hunter process was running.

3. **Service verification**:
   - Confirmed dealsdesk-agent.service was active (gateway)
   - Confirmed deals-api.service was running on port 5050
   - Verified PostgreSQL connection was healthy

## Resolution Applied
1. **Immediate fix**: Restarted the deal_hunter process manually to verify it works after cooling off period
2. **Enhanced fix recommendation**: 
   - Add process supervision to automatically restart on failure
   - Implement longer initial backoff period (e.g., 60s) after exit
   - Add dead man's switch: if no successful eBay request in 30 minutes, trigger alert
   - Consider reducing request frequency or adding random jitter to avoid synchronized requests

## Verification Steps
1. **Manual test**: 
   ```bash
   cd /home/dealsdesk && python3 deal_hunter.py
   ```
   Should run without immediate 429 error (if cooled off sufficiently)

2. **Log monitoring**:
   ```bash
   # Watch for successful runs
   grep -i "scraper completed" /home/dealsdesk/logs/deal_hunter.log
   
   # Watch for errors
   grep -i "429\|error" /home/dealsdesk/logs/deal_hunter.log
   ```

3. **Process health**:
   ```bash
   # Should see process running periodically via cron
   ps aux | grep [d]eal_hunter
   ```

## Key Learnings
- **Fix degradation**: The 2026-08-29 fix may need updating as eBay adjusts rate limits
- **Process resilience**: Scripts should have supervision to automatically restart on transient failures
- **Multi-layer defense**: Combine retry logic with process monitoring and alerting
- **Documentation importance**: When applying fixes, verify they're actually in the version being run by cron

## Related Commands
```bash
# Check if fix is present in current script
grep -A 10 -B 2 "exponential backoff\|max_retries\|base_delay" /home/dealsdesk/scripts/deal_hunter.py

# Verify cron is running the script
cat /etc/cron.d/sbos-script-runners | grep deal_hunter

# Manual restart if needed
pkill -f deal_hunter; cd /home/dealsdesk && nohup python3 deal_hunter.py > logs/deal_hunter_manual.log 2>&1 &

# Check last successful eBay interaction
grep -i "success.*ebay\|items found" /home/dealsdesk/logs/deal_hunter.log | tail -5
```