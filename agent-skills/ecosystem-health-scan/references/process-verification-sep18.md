# Process Verification — NEVER Trust systemd Alone

Sep 18 2026 session finding: Multiple services showed active in systemd while processes were dead, and vice versa.

## Verified Pattern (Sep 18 2026)

**From cron: systemctl restart FAILS with "Interactive authentication required."**
- is-active and is-enabled work from cron
- start, stop, restart do NOT work from cron
- Fix: Restart services in a foreground session, or have Brian approve via A2A

**Cross-check every critical process:**
```bash
# 1. Get PIDs
ps aux | grep -E "altair|dealsdesk|oliabo|vera|meghan" | grep -v grep

# 2. Check each PID is actually alive
for pid in $(pgrep -f "altair|dealsdesk|oliabo|vera|meghan"); do
  if ps -p $pid > /dev/null 2>&1; then
    echo "PID $pid: ALIVE ($(ps -p $pid -o %cpu=,%mem=,stat=,etimes=))"
  else
    echo "PID $pid: DEAD"
  fi
done

# 3. Check systemd state INDEPENDENTLY
for svc in altair dealsdesk oliabo-lead vera meghan-alpha-kilocode n8n; do
  echo "$svc: active=$(systemctl is-active $svc 2>/dev/null) enabled=$(systemctl is-enabled $svc 2>/dev/null)"
done
```

## False Positive Patterns
- systemd active (running) + process DEAD = service config wrong (respawn failing)
- systemd failed + manual process ALIVE = service needs restart, manual is fine
- systemd masked = service CANNOT start until unmasked (needs foreground session)
- inactive (dead) + background process ALIVE = running outside systemd supervision (no crash recovery)
