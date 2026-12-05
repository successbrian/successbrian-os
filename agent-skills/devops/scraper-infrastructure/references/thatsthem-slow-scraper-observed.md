# That's Them Slow Scraper — Observed June 27, 2026

## Node Status Diagnosis

When checking thatsthem_slow_scraper across nodes:
- **Alpha:** Check process with `pgrep -f thatsthem_slow_scraper` and `ps aux | grep thatsthem`
- **Zero:** SSH may timeout (`ssh: connect to host foxtrot4 port 22: Connection timed out`). This doesn't mean Zero is down.
- **Authoritative source:** `llm_trainer.altair.node_heartbeat` table shows all nodes as `online`

## Rate Limit Behavior

The scraper correctly handles HTTP 429 with automatic 1-hour cooldown:
- Log shows consecutive rate limit hits: `Rate limited (x1)`, `Rate limited (x2)`...
- Each hit triggers `Waiting 60 min...` 
- No manual intervention needed — scraper resumes automatically after cooldown
- When the same lead is repeatedly rate-limited, the IP-level cooldown on That's Them side enforces the wait period

## Process Verification Pattern

```bash
# Get PID and start time
pgrep -f thatsthem_slow_scraper
ps -p <PID> -o pid,lstart,cmd --no-headers

# Check log timestamps for runtime duration
head -5 /home/successbrian/thatsthem_alpha.log  # shows start time
tail -5 /home/successbrian/thatsthem_alpha.log   # shows current activity
```

## SSH Connectivity Issues

SSH to foxtrot4 (Zero) may fail with timeout. Alternative: query node_heartbeat table directly:

```bash
psql -h /var/run/postgresql -U successbrian -d llm_trainer -t -A \
  -c "SELECT node_name, last_heartbeat, status FROM altair.node_heartbeat ORDER BY node_name;"
```