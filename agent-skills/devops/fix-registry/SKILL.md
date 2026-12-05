---
name: fix-registry
description: Problem → fix mapping for auto-healing production issues.
tags: [self-healing, auto-fix, sbos]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Fix Registry

## Philosophy
**System fixes it. Brian sees the confirmation, not the problem.**

When a message arrives that says "X is broken" — the system says "fix it" to itself, executes the fix, and only tells Brian "X was broken, I fixed it" if genuinely useful.

**Three actions:**
- `SILENT_FIX` — system fixes it, logs it, never bothers Brian
- `BRIEF_BRIAN` — fixed, but Brian should know (one line max)
- `ESCALATE` — can't fix this, needs Brian's judgment

---

## Registry: Problem → Fix Mapping

### Systemd Service Dead

**Detection:** Alert that a systemd service is inactive
**Fix:**
```bash
systemctl status <service>
systemctl show <service> -p ExecStart --value  # verify script exists
# missing script -> ESCALATE immediately
# script exists -> systemctl restart <service> && sleep 5 && systemctl status <service>
```
**Type:** `SILENT_FIX`

**Resolution Tracking:**
```bash
# After successful fix, resolve the alert
/usr/bin/python3 -c "
import sys; sys.path.append('/home/successbrian/scripts')
from alert_resolution import resolve_alert
resolve_alert(
    fingerprint='<computed-from-original-alert>',
    fix_type='auto',
    fix_details={'action': 'restarted <service>', 'service': '<service>'},
    verification_checks={'systemctl_status': 'active'},
    resolved_by='system'
)
"
```

---

### Cron Job Stale

**Detection:** "job X last ran 3+ hours ago, expected 15 min"
**Fix:**
```bash
# Layer 1: scheduler alive?
systemctl status <scheduler-service>

# Layer 2: followup job queries right table?
PGPASSWORD= your-password-here -h /var/run/postgresql -U successbrian -d <db> \
  -c "SELECT COUNT(*) FROM <actual_table> WHERE <condition>"

# count > 0 → scheduler sick → restart scheduler
# count = 0 → data genuinely absent → SILENT (not a bug)
```
**Type:** `SILENT_FIX` or `SILENT`

---

### MSV Scraper Cloudflare Block

**Detection:** MSV spotcheck finds 0 results or proxy errors
**Fix:**
```bash
# Check alternate path health first
PGPASSWORD= your-password-here -h /var/run/postgresql -U successbrian -d people_unified \
  -c "SELECT count(*) FROM people WHERE msv_date > NOW() - INTERVAL '1 hour'"

# Alternate healthy (100+/hr): legacy scraper is dead infra -> SILENT_FIX
# Both dead: restart scraper, adjust jitter, check proxy -> BRIEF_BRIAN
```
**Type:** `SILENT_FIX` or `BRIEF_BRIAN`

**Resolution Tracking:**
```bash
# After successful fix, resolve the alert
/usr/bin/python3 -c "
import sys; sys.path.append('/home/successbrian/scripts')
from alert_resolution import resolve_alert
resolve_alert(
    fingerprint='<computed-from-original-alert>',
    fix_type='auto',
    fix_details={'action': 'restarted msv-firefox scrapers', 'services': ['msv-firefox@1','msv-firefox@2','msv-firefox@3','msv-firefox@4']},
    verification_checks={'msv_throughput_1h': 200, 'scraper_health': 'all_active'},
    resolved_by='system'
)
"
```

---

### PostgreSQL Connection Exhaustion

**Detection:** "too many connections" or connection errors in logs
**Fix:**
```bash
# Kill idle connections
PGPASSWORD= your-password-here -h /var/run/postgresql -U successbrian -d postgres -c "
SELECT pid, usename, state, now() - state_change AS idle
FROM pg_stat_activity
WHERE state = 'idle' AND state_change < now() - INTERVAL '10 minutes'
ORDER BY idle DESC"

# Then: pg_terminate_backend(pid) for stuck idles

# Recurring → add pgBouncer or increase max_connections
```
**Type:** `SILENT_FIX`

---

### DeepSeek Balance Low / API Fail — RETIRED 2026-12-05 (DeepSeek cloud removed; Sonic-only)

**Detection:** DeepSeek 429 or balance alert
**Fix:**
```bash
/usr/bin/python3 /home/successbrian/scripts/free_fallback_refresh.py

# (Retired — DeepSeek lane removed 2026-12-05; Sonic is the base model, no fallbacks.)
# All providers fail -> ESCALATE with revenue impact
```
**Type:** `BRIEF_BRIAN` or `ESCALATE`

**Resolution Tracking:**
```bash
# After successful fix, resolve the alert
/usr/bin/python3 -c "
import sys; sys.path.append('/home/successbrian/scripts')
from alert_resolution import resolve_alert
resolve_alert(
    fingerprint='<computed-from-original-alert>',
    fix_type='auto',
    fix_details={'action': 'activated free fallback chain', 'fallbacks': ['kilocode','ollama']},
    verification_checks={'llm_calls_working': True, 'providers': ['kilo-auto/free','nemotron-3-ultra:free']},
    resolved_by='system'
)
"
```

---

### Memory / Disk Pressure

**Detection:** System alert or cron spotcheck
**Fix:**
```bash
free -m && df -h /

# Disk full: rotate/trim logs
journalctl --disk-usage
find /var/log -name "*.gz" -mtime +30 -delete

# Memory high: identify top consumer, restart if safe
ps aux --sort=-%mem | head -10
```
**Type:** `SILENT_FIX` or `ESCALATE` (hardware failure)

---

### Enrichment Pipeline Stall

**Detection:** "no pending items but ingestion is running"
**Fix:**
```bash
# Queue starvation vs worker failure
PGPASSWORD= your-password-here -h /var/run/postgresql -U successbrian -d ecosystem_central \
  -c "SELECT status, COUNT(*) FROM lead_scraper.oliabo_leads
      WHERE created_at > NOW() - INTERVAL '1 hour' GROUP BY status"

# new=100%, others stale → stage-transition broken → restart pipeline_grader
# pending=0, done>0 → queue starved → SILENT (nothing to fix)
```
**Type:** `SILENT_FIX` or `SILENT`

---

### Duplicate Meghan/Altair Messages

**Detection:** 3+ identical messages from same agent within 60 seconds
**Root causes (verified 2026-09-02, tracked in `public.dedup_log`):**
1. **Meghan heartbeat double-write** — 2-3x per cycle. Fix: `meghan_intel_bridge.py` idle filtering + Redis seen-set dedup (deployed).
2. **`escalate_to_brian()` feedback loop** — 6h cooldown not respected, re-inserts every 1-2h. Fix: patch `production_reactions.py` cooldown + mark alert `escalated=true` after first push.
3. **`record_sent()` does INSERT not UPDATE** — every delivered msg = 2 outbox rows. Fix: change `successbrian-svc` `record_sent` to UPDATE the queued row instead of inserting a new one.
4. **Hourly threshold misconfig** — `personal_signups_hourly` threshold 0.0416 (= monthly÷hours) fires every hour. Fix: remove hourly signup alert, keep daily/monthly only.

**Fix:**
```bash
/usr/bin/python3 /home/successbrian/scripts/meghan_intel_bridge.py

redis-cli -h 127.0.0.1 -p 6379 -a RedisA2A2026SecurePass SCARD pg2redis:seen_hashes
# Should be thousands; if small → Redis was flushed, re-populate
```
**Type:** `SILENT_FIX`

---

### Missing ExecStart Script (Code Path Gone)

**Detection:** Systemd fails with status=200/CHDIR or status=2/INVALIDARGUMENT
**Fix:**
```bash
# NEVER restart — enters restart loop
systemctl show <service> -p ExecStart --value
ls -la <script-path>

# Missing:
systemctl disable --now <service>  # stop restart loop
# ESCALATE with exact missing path
```
**Type:** `ESCALATE` — human restore needed

---

## Escalation Criteria

**Only escalate when:**
1. Fix requires a decision (approve/reject, tradeoff)
2. Requires credentials only Brian has
3. Same problem failed auto-fix 3+ times
4. Revenue impact: money being lost right now
5. Brian explicitly needs to know (security, data loss)

**Never escalate:**
- Routine health OK / all systems nominal
- Idle cycle reports
- Known issues already being worked
- Problems that auto-fixed successfully
- Alerts that are false positives (verify against live DB first)

---

## Quick Lookup Table

| Problem | Type | Brian Sees? |
|---------|------|-------------|
| Service dead + script exists | SILENT_FIX | No |
| Service dead + script missing | ESCALATE | Yes |
| MSV blocked, alt path OK | SILENT_FIX | No |
| MSV blocked, alt path dead | BRIEF_BRIAN | Yes |
| DeepSeek exhausted, fallbacks OK | RETIRED 2026-12-05 | DeepSeek cloud removed |
| All LLM providers failing | ESCALATE | Yes |
| Queue starved (no input) | SILENT | No |
| Cron stale (data empty) | SILENT | No |
| Cron stale (scheduler dead) | SILENT_FIX | Restarted |
| PG connections exhausted | SILENT_FIX | No |
| Disk/memory pressure | SILENT_FIX | No |
| Duplicate messages | SILENT_FIX | No |
| Site returns 0 results | SILENT | No |

---

## Adding New Patterns

When you encounter a new auto-fixable problem:

1. Document detection method (what triggered it)
2. Write the fix command sequence
3. Add to this registry with type
4. If fix requires judgment -> `ESCALATE` with clear question
5. **Add resolution tracking** -- after successful fix, call `resolve_alert()` from `/home/successbrian/scripts/alert_resolution.py` to mark the original alert as resolved in the knowledge_bridge/agent_dreams/question_engine channels

## Alert Resolution Tracking (NEW Sep 2026)

**Problem:** Alerts remain in `altair.knowledge_bridge`, `altair.agent_dreams`, and `altair.question_engine` indefinitely even after the issue is fixed. This creates alert fatigue and false-positive noise.

**Solution:** Use `alert-resolution-tracking` skill + `alert_resolutions` table to:
- Register alerts on detection (with fingerprint for dedup)
- Resolve alerts after verified fix
- Auto-archive after 7 days, purge after 30 days
- Track recurrence count for flaky fixes

**Integration:** Every fix in this registry should call `resolve_alert()` after successful verification. See `alert-resolution-tracking` skill for full details.

---

## Related Skills

- `production-alert-remediation` — detailed diagnostic sequences, false-positive acknowledgment, two-layer bug patterns
- `lyra-auto-healing` — Lyra's 19-category classification and auto-restart patterns
- `infrastructure-triage` — OOM patterns, systemd pitfalls, enrichment pipeline overload
