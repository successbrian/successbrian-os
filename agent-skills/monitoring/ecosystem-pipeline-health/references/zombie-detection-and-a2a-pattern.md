# Zombie Detection and A2A Inbox Patterns

Session: 2026-09-16 17:14 CDT. Verified patterns from pipeline health check.

## Zombie Process Detection

### Check Pattern
```bash
ps -eo pid,etime,%cpu,comm,args | grep -E 'vera_enricher|thatsthem-scraper|thatsthem_slow|holehe' | grep -v grep
```

### Zombie Indicators
- **0% CPU + age > 1 day** = zombie (not functional)
- **Service ACTIVE but PID persists for days** = stale process not reaped by systemd
- Key suspects from Sep 16 session:
  - thatsthem_slow_scraper: PID 15862, 8d 3hr at 0% CPU
  - thatsthem_scraper --id=2: PID 40001, 5d 14hr at 0% CPU
  - thatsthem_scraper --id=1: PID 40112, 5d 14hr at 0% CPU
  - holehe: PID 2562, orphaned on amanda64@eircom.net

### Cross-Check
```bash
systemctl is-active thatsthem-scraper@1 thatsthem-scraper@2 thatsthem-slow-scraper vera-enricher 2>&1
```
Services may be ACTIVE while orphaned PIDs persist.

## A2A Inbox Pattern (Mavity Watchdog)

### File Pattern
- `~/.a2a-alert` — boolean marker (contains "alert" when unread messages exist)
- `~/A2A-INBOX.md` — actual message content from other agents (Mavity Watchdog, etc.)

### Processing Steps
1. Check if `~/.a2a-alert` exists
2. If yes, read `~/A2A-INBOX.md`
3. Process messages (log to knowledge_bridge, act on alerts)
4. Clear both files: write minimal marker to `.a2a-alert`, write clearance note to `A2A-INBOX.md`

### Example: Mavity Watchdog Alerts (Sep 16 session)
Alerts received:
- Failed to restart pgbouncer (urgency: routine)
- Failed to restart n8n (urgency: routine)
- Failed to restart sbos-autonomous-monitor (urgency: routine)

### Race Warning
Local A2A poller may clear files while a background writer repopulates them. Treat a one-time zero-byte check as proof only of the instant checked, not proof that no pending message exists.

See `a2a-escalation-patterns` skill for the full fallback chain and security scan details.
