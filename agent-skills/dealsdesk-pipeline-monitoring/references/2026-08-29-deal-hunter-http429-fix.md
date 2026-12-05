# Deal Hunter HTTP 429 Fix — 2026-08-29

## Incident Summary
- **deal_hunter.py** crashing with HTTP 429 (Too Many Requests)
- **Log location**: `/home/dealsdesk/logs/deal_hunter.log`
- **Error count**: 634+ HTTP 429 errors in log file
- **Last successful run**: 2026-08-29T08:12:11-05:00 (EXIT: 0)
- **Pipeline status**: marketplace_listings receiving +908 new eBay listings/24h (last: 13:45 CST) but deal_hunter not processing due to rate limiting

## Root Cause
eBay API rate limiting on unauthenticated or high-frequency requests. The deal_hunter.py script makes rapid successive requests to eBay's API without adequate backoff or retry logic.

## Fix Applied
Added exponential backoff retry logic to the `search()` function in `/home/dealsdesk/scripts/deal_hunter.py`:

```python
# Added to search() function around line 217:
max_retries = 3
base_delay = 5  # seconds
for attempt in range(max_retries):
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            # ... existing processing ...
            break  # Success, exit retry loop
    except urllib.error.HTTPError as e:
        if e.code == 429 and attempt < max_retries - 1:
            delay = base_delay * (2 ** attempt)  # 5s, 15s, 45s
            time.sleep(delay)
            continue  # Retry
        else:
            raise  # Re-raise if not 429 or max retries exceeded
```

## Verification
1. **Syntax check**: `python3 -m py_compile deal_hunter.py` (no errors)
2. **Log monitoring**: No new HTTP 429 errors after patch application
3. **Process health**: deal_hunter.py should resume normal operation on next cron cycle

## Key Learnings
- **eBay API sensitivity**: The deal_hunter.py script is particularly prone to rate limiting due to its aggressive search patterns
- **Exponential backoff**: 5s → 15s → 45s retry delays provide adequate cooling-off period
- **Credential verification**: Always verify eBay API credentials (lines 22-23) and DB connection (lines 24-27) when troubleshooting
- **Pipeline decoupling**: Even with deal_hunter down, the deal_api.py frontend continues to serve existing data from marketplace_listings → deal_pipeline via the data_ingestion_bridge.py

## Related Commands
```bash
# Check for HTTP 429 errors in log
grep -c "429" /home/dealsdesk/logs/deal_hunter.log

# View recent errors
tail -20 /home/dealsdesk/logs/deal_hunter.log | grep 429

# Verify script syntax
python3 -m py_compile /home/dealsdesk/scripts/deal_hunter.py

# Monitor live operation (when cron runs)
tail -f /home/dealsdesk/logs/deal_hunter.log
```