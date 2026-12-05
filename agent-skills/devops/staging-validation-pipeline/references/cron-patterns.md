# Cron Patterns Reference

Scheduling patterns for validation pipelines and related jobs.

## Validation Pipeline

### High Frequency (Recommended)
```bash
# Every 15 minutes — keeps staging queue low, near real-time promotion
*/15 * * * * python3 /home/dealsdesk/scripts/validate_and_promote_listings.py >> /home/dealsdesk/logs/validate_promote.log 2>&1
```

**Use when**: High-volume scrapers, need low latency from scrape to promotion

### Medium Frequency
```bash
# Every hour — lower resource usage, still responsive
0 * * * * python3 /home/dealsdesk/scripts/validate_and_promote_listings.py >> /home/dealsdesk/logs/validate_promote.log 2>&1
```

**Use when**: Moderate volume, cost-sensitive environment

### Low Frequency (Batch)
```bash
# Every 6 hours — batches up, lower overhead
0 */6 * * * python3 /home/dealsdesk/scripts/validate_and_promote_listings.py >> /home/dealsdesk/logs/validate_promote.log 2>&1
```

**Use when**: Low volume, strict rate limits, cost optimization

---

## Daily Monitor

### 4:30 AM (Main Start)
```bash
# 4:30am daily — main daily run, checks all discount_pct >= 50 listings
30 4 * * * python3 /home/dealsdesk/listing_activity_monitor.py >> /home/dealsdesk/logs/listing_monitor.log 2>&1
```

### Additional Daily Runs
```bash
# 10:30am — second check
30 10 * * * python3 /home/dealsdesk/listing_activity_monitor.py >> /home/dealsdesk/logs/listing_monitor.log 2>&1

# 2:30pm — third check
30 14 * * * python3 /home/dealsdesk/listing_activity_monitor.py >> /home/dealsdesk/logs/listing_monitor.log 2>&1

# 10:30pm — final check of day
30 22 * * * python3 /home/dealsdesk/listing_activity_monitor.py >> /home/dealsdesk/logs/listing_monitor.log 2>&1
```

**Use when**: Need 4x/day verification of Insane/Steal listings

---

## Cron Expression Reference

| Schedule | Expression | Description |
|----------|------------|-------------|
| Every minute | `* * * * *` | Continuous |
| Every 5 minutes | `*/5 * * * *` | Near real-time |
| Every 15 minutes | `*/15 * * * *` | Recommended for validation |
| Every 30 minutes | `*/30 * * * *` | Moderate frequency |
| Hourly | `0 * * * *` | Standard batch |
| Every 2 hours | `0 */2 * * *` | Low frequency |
| Every 6 hours | `0 */6 * * *` | Batch processing |
| Daily at 4:30am | `30 4 * * *` | Morning start |
| Daily at 10:30am | `30 10 * * *` | Mid-morning |
| Daily at 2:30pm | `30 14 * * *` | Afternoon |
| Daily at 10:30pm | `30 22 * * *` | End of day |
| Weekly Sunday | `0 0 * * 0` | Weekly batch |
| Monthly 1st | `0 0 1 * *` | Monthly maintenance |

---

## Environment-Specific Patterns

### High Volume (10k+ items/day)
```bash
# Validation every 15 min
*/15 * * * * /path/validate_promote.py --batch 500

# Monitor every 4 hours
0 */4 * * * /path/activity_monitor.py
```

### Rate Limited APIs (eBay ~100 calls/min)
```bash
# Validation with built-in throttling
*/15 * * * * /path/validate_promote.py --batch 200 --delay 1

# Monitor 4x/day
30 4,10,14,22 * * * /path/activity_monitor.py
```

### Cost Optimized (Low Priority)
```bash
# Validation hourly
0 * * * * /path/validate_promote.py --batch 300

# Monitor 2x/day
30 4,16 * * * /path/activity_monitor.py
```

---

## System Crontab vs User Crontab

### User Crontab (Recommended for Apps)
```bash
crontab -e
# Edit user's crontab
```

### System Crontab (/etc/cron.d/)
```bash
# /etc/cron.d/dealsdesk-validate
*/15 * * * * successbrian /home/dealsdesk/scripts/validate_and_promote_listings.py >> /home/dealsdesk/logs/validate_promote.log 2>&1

# /etc/cron.d/dealsdesk-monitor
30 4,10,14,22 * * * successbrian /home/dealsdesk/listing_activity_monitor.py >> /home/dealsdesk/logs/listing_monitor.log 2>&1
```

**System crontab advantages**: Runs as specific user, survives reboots, visible in /etc/cron.d/

---

## Logging Patterns

### Standard Logging
```bash
# Append to log with timestamp
*/15 * * * * python3 /path/script.py >> /var/log/app.log 2>&1
```

### Rotating Logs (with logrotate)
```bash
# /etc/logrotate.d/dealsdesk
/var/log/dealsdesk/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 644 successbrian successbrian
}
```

### Structured JSON Logging (for ELK/Splunk)
```python
# In script
import json
import logging

class JSONFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        })

handler = logging.FileHandler('/var/log/validate_promote.json')
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)
```

---

## Monitoring Cron Health

### Dead Man's Switch
```bash
# /etc/cron.d/dealsdesk-watchdog
# If validate_promote.log hasn't been written in 30 min, alert
*/5 * * * * root test $(($(date +%s) - $(stat -c %Y /home/dealsdesk/logs/validate_promote.log))) -gt 1800 && echo "VALIDATION PIPELINE STALLED" | mail -s "ALERT" admin@example.com
```

### Heartbeat File
```bash
# In validation script
with open('/tmp/validate_promote.heartbeat', 'w') as f:
    f.write(str(int(time.time())))

# Watchdog checks
*/5 * * * * root test $(($(date +%s) - $(cat /tmp/validate_promote.heartbeat))) -gt 300 && alert
```

---

## Cron Testing

### Dry Run
```bash
# Test command without scheduling
python3 /home/dealsdesk/scripts/validate_and_promote_listings.py --dry-run
```

### Single Execution
```bash
# Run once now
python3 /home/dealsdesk/scripts/validate_and_promote_listings.py --batch 100
```

### Debug Mode
```bash
# Verbose output
python3 /home/dealsdesk/scripts/validate_and_promote_listings.py --batch 10 --verbose
```

---

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| Cron not running | Environment missing PATH | Use absolute paths in script or set PATH in crontab |
| Script fails silently | No error logging | Add `2>&1` and check log file |
| Multiple instances | Previous run stuck | Add lock file: `flock -n /tmp/validate.lock -c 'python3 ...'` |
| Timezone issues | Cron uses system TZ | Set `TZ=America/Chicago` in crontab or script |
| Rate limiting | Too many API calls | Reduce batch size, add delays |