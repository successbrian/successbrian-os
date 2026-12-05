# Sep 17 2026 — Two Versions of production_reactions.py with Different Capabilities

## Summary
During the Sep 17 2026 cron run, discovered **two different versions** of `production_reactions.py` on the system with significant capability differences. The `/home/successbrian/.hermes/scripts/` version is the active production version; the workspace version is stale.

## Locations & Status

| Path | Status | Notes |
|------|--------|-------|
| `/home/successbrian/.hermes/scripts/production_reactions.py` | **ACTIVE PRODUCTION** | Current cron target, has recent fixes |
| `/home/agents/workspace/production_reactions.py` | STALE | Older version, missing recent improvements |

## Key Differences (Diff Summary)

### 1. Database Connection for people_unified (line ~55)
```python
# Workspace (STALE)
user="memory_writer", password="Mem0ry_Wr1t3!2026"

# Scripts (ACTIVE)
user=ECOSYSTEM_USER, password=ECOSYSTEM_PASS  # Uses env vars
```

### 2. `mark_alert_acknowledged()` Function — **CRITICAL DIFFERENCE**
```python
# Workspace (STALE) — HAS DEADLOCK RETRY LOGIC (lines 372-395)
def mark_alert_acknowledged(conn, alert_id, max_retries=3):
    import time
    for attempt in range(max_retries):
        try:
            ch = conn.cursor()
            ch.execute("UPDATE production_alerts SET acknowledged = true, acknowledged_at = NOW() WHERE id = %s", (alert_id,))
            conn.commit()
            return
        except psycopg2.errors.DeadlockDetected as e:
            conn.rollback()
            if attempt < max_retries - 1:
                time.sleep(0.1 * (2 ** attempt))
                continue
            raise

# Scripts (ACTIVE) — NO DEADLOCK RETRY (lines 375-382)
def mark_alert_acknowledged(conn, alert_id):
    ch = conn.cursor()
    ch.execute("UPDATE production_alerts SET acknowledged = true, acknowledged_at = NOW() WHERE id = %s", (alert_id,))
    conn.commit()
```

**Impact**: Production version will crash on deadlock instead of retrying. Workspace version has proper exponential backoff retry.

### 3. Reaction Map — **Missing/Extra Entries**
```python
# Workspace (STALE) — HAS deprecated hourly metric
"oliabo_signups.personal_signups_hourly": {
    "fix": check_oliabo_pipeline,
    "escalate_after_minutes": 30,
    "description": "Oliabo personal signups below hourly pace",
},

# Scripts (ACTIVE) — REMOVED deprecated metric, UPDATED description
"email_engagement.email_engagement_hour": {
    "fix": check_email_pipeline,
    "escalate_after_minutes": 60,
    "description": "Email engagement (opens+clicks) at zero - verify emails sending and content",
},
```

### 4. Missing `conn.commit()` Calls in Workspace Version
Scripts version has `conn.commit()` after:
- `check_oliabo_scrapers()` (line ~149)
- `check_email_pipeline()` (line ~169)
- `check_revenue_pipeline()` (line ~202)
- `check_oliabo_pipeline()` (line ~268)

Workspace version is missing these — changes won't persist.

### 5. `show_alerts_and_reactions()` Display Map
Scripts version includes `email_engagement.email_engagement_hour` in `reaction_keys` (line 558); workspace version does not.

## Cron Execution Result (Sep 17 ~02:00 CDT)

### Dry-Run Output (2 alerts)
```
[DRY RUN] Reacting to revenue.flip_deals_24h (severity=critical)
  Current: 0.0 | Target: 5.0
  → [DRY RUN] Would execute fix function

[DRY RUN] Reacting to revenue.revenue_day (severity=critical)
  Current: 0.0 | Target: 164.0
  → [DRY RUN] Would execute fix function
```

### Live DB Verification (BEFORE execution)
```sql
-- Active alerts (unacknowledged, unresolved)
id  | pipeline_name |  metric_name   | current_value | threshold_value | severity | acknowledged | triggered_at
----+---------------+----------------+---------------+-----------------+----------+--------------+---------------------------
2097 | revenue       | flip_deals_24h |           0.0 |             5.0 | critical | f            | 2026-09-17 02:00:09.236318-05
2098 | revenue       | revenue_day    |           0.0 |           164.0 | critical | f            | 2026-09-17 02:00:09.713382-05

-- Revenue pipeline state (confirmed dead)
flip_deals |  profit  
-----------+----------
       426 | 52212.14  -- 426 deals, $52K profit potential

events_7d | rev_7d 
----------+--------
        0 |      0   -- 0 velocity events in 7 days

-- Recent escalations (within 6h cooldown)
id   | agent  | message_text                                              | created_at
-----+--------+-----------------------------------------------------------+---------------------------
65580 | altair | PRODUCTION ALERT: revenue.flip_deals_24h = 0.0 (target 5.0) | 2026-09-17 02:00:09.236318-05
65581 | altair | PRODUCTION ALERT: revenue.revenue_day = 0.0 (target 164.0)  | 2026-09-17 02:00:09.713382-05
```

### Live Execution Result
```
Reacting to revenue.flip_deals_24h (severity=critical)
  → Diagnosing revenue pipeline...
    Deal pipeline — SCRAPPED: 5561, GRADED: 3490, DISCOVERED: 32
    Flip pipeline deals — 426 deals, $52212 profit potential
    Velocity events (7d) — 0 events, $0 revenue
  → Suppressing duplicate escalation for revenue.flip_deals_24h (cooldown active)

Reacting to revenue.revenue_day (severity=critical)
  → Diagnosing revenue pipeline...
    (same output)
  → Suppressing duplicate escalation for revenue.revenue_day (cooldown active)
```

**Outcome**: Both fixes executed (`check_revenue_pipeline()`), both acknowledged, both escalation suppressed by 6h cooldown (escalations at 02:00 CDT today). Correct [SILENT] outcome.

## Action Required

1. **Merge workspace → scripts**: The workspace version has the superior `mark_alert_acknowledged()` with deadlock retry. This must be ported to the production scripts version.

2. **Remove stale workspace copy**: `/home/agents/workspace/production_reactions.py` should be deleted or clearly marked as deprecated to prevent confusion.

3. **Verify production version has all recent fixes**: The scripts version should have:
   - Deadlock retry in `mark_alert_acknowledged()`
   - All `conn.commit()` calls after diagnostic functions
   - Updated reaction map (no `personal_signups_hourly`, correct `email_engagement.email_engagement_hour`)

## Verification Commands
```bash
# Compare versions
diff /home/agents/workspace/production_reactions.py /home/successbrian/.hermes/scripts/production_reactions.py

# Check which version cron uses (should be scripts)
grep -n "production_reactions.py" /etc/cron.d/* 2>/dev/null || crontab -l | grep production_reactions
```

## Related
- `references/2026-09-17-production-reactions.md` — Sep 17 full run details
- `references/2026-09-17-cron-verification-vera-hup-revenue-still-dead.md` — Sep 17 cron verification
- `scripts/cooldown-verify.sh` — Cooldown verification utility