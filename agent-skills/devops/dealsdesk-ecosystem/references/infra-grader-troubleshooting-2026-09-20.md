# Infra Grader Troubleshooting Guide
## When `grade_infra_local.py` shows "Graded 0 items"

This document outlines the diagnostic steps to take when the local infra grader runs but processes zero items.

### Quick Checks
1. **Verify grader process is running**:
   ```bash
   ps aux | grep grade_infra_local | grep -v grep
   ```

2. **Check sourcing engine status** (feeds the queue):
   ```bash
   ps aux | grep infra_sourcing_engine | grep -v grep
   ```

3. **Examine grading queue status**:
   ```sql
   SELECT status, COUNT(*) 
   FROM grading_queue 
   GROUP BY status 
   ORDER BY status;
   ```

4. **Test SearXNG connectivity** (critical for market pricing):
   ```bash
   # Test if port 8891 is open
   timeout 5 bash -c 'cat < /dev/null > /dev/tcp/127.0.0.1/8891' && echo "SearXNG port open" || echo "SearXNG port closed/firewalled"
   
   # Test actual search (if port open)
   curl -s "http://127.0.0.1:8891/search?q=test&format=json&engines=bing" | head -5
   ```

5. **Inspect pending items** (if any):
   ```sql
   SELECT gq.id, gq.listing_id, ml.title, ml.price, ml.scraped_via
   FROM grading_queue gq
   JOIN marketplace_listings ml ON gq.listing_id = ml.id
   WHERE gq.status = 'pending'
   LIMIT 5;
   ```

### Common Causes & Solutions

#### Cause: Empty Queue
- **Symptoms**: `SELECT COUNT(*) FROM grading_queue WHERE status = 'pending';` returns 0
- **Solution**: Verify sourcing engine (`infra_sourcing_engine.py`) is running and pushing items to the queue. Check its logs in `system_operations_log`.

#### Cause: SearXNG Down
- **Symptoms**: Grader falls back to `price * 1.4` but no items meet salvage/discount thresholds
- **Solution**: Check SearXNG service status. Restart if needed: `systemctl restart searxng` (or however it's managed on your system)
- **Note**: The grader will still run but may grade fewer items until SearXNG recovers.

#### Cause: Price Filter
- **Symptoms**: Items in queue but all have `price < 1`
- **Solution**: These are intentionally skipped by the grader (see line 73 in grade_infra_local.py). Check source data quality.

#### Cause: No Hardware Indicators
- **Symptoms**: Items in queue but none match `hw_indicators` list
- **Solution**: Verify sourcing queries are targeting appropriate hardware. Check `hw_indicators` list in grade_infra_local.py for completeness.

#### Cause: Insufficient Discount
- **Symptoms**: Items processed but all have discount < 10% (minimum for "Deal" tier)
- **Solution**: May indicate market conditions changed or sourcing is pulling overpriced items. Check actual eBay prices vs asking prices.

#### Cause: Database Locks
- **Symptoms**: Grader appears to hang or process very slowly
- **Solution**: Check for competing processes:
  ```sql
  SELECT pid, state, wait_event_type, wait_event 
  FROM pg_stat_activity 
  WHERE query LIKE '%grading_queue%' 
    AND pid != pg_backend_pid();
  ```

### Verification After Fixes
After addressing any issues, run the grader manually to verify:
```bash
timeout 60 python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py
```
Expected output should show graded items with price/market/discount/tier information.

### Prevention
- Monitor SearXNG health as part of regular ecosystem checks
- Ensure sourcing engine and grader are both running via their respective systemd services or cron jobs
- Set up alerts for when grading queue remains empty for extended periods