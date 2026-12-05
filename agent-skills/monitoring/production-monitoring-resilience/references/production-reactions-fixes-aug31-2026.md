# production_reactions.py Fixes — Aug 31 2026

## Summary
Fixed 4 critical bugs in `/home/successbrian/.hermes/scripts/production_reactions.py` that broke automated reactions and escalation.

## Changes Made

### 1. Escalation Now Writes to Outbox (was: duplicate alert insertion)
**File:** `production_reactions.py`, function `escalate_to_brian()`

**Before:**
```python
def escalate_to_brian(conn, alert):
    ch = conn.cursor()
    ch.execute("""
        INSERT INTO production_alerts
            (pipeline_name, metric_name, current_value, threshold_value,
             direction, severity, message, suggested_action, goal_id,
             triggered_at, acknowledged, acknowledged_at)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW(),false,null)
        ON CONFLICT DO NOTHING
    """, (alert[1], alert[2], alert[3], alert[4],
          'below', alert[5], f"ESCALATED: {alert[6]}",
          f"Requires Brian attention: {alert[8]}", alert[9]))
```

**After:**
```python
def escalate_to_brian(conn, alert):
    # Insert into outbox so altair gateway forwards to Brian
    outbox_conn = get_conn()
    try:
        ch = outbox_conn.cursor()
        ch.execute("""
            INSERT INTO public.successbrian_outbox
                (agent, message_text, priority, created_at)
            VALUES (%s, %s, %s, NOW())
        """, ('altair',
              f"PRODUCTION ALERT: {alert[1]}.{alert[2]} is {alert[3]:.1f} (target {alert[4]:.1f}). {alert[6]}",
              1))
    finally:
        outbox_conn.close()
    # Also record in production_alerts for tracking (acknowledged=true)
    ch = conn.cursor()
    ch.execute("""
        INSERT INTO production_alerts
            (pipeline_name, metric_name, current_value, threshold_value,
             direction, severity, message, suggested_action, goal_id,
             triggered_at, acknowledged, acknowledged_at)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,NOW(),true,NOW())
        ON CONFLICT DO NOTHING
    """, (alert[1], alert[2], alert[3], alert[4],
          'below', alert[5], f"ESCALATED: {alert[6]}",
          f"Requires Brian attention: {alert[8]}", alert[9]))
```

**Why:** The altair gateway only reads `public.successbrian_outbox` for Telegram forwarding. Duplicate `production_alerts` rows never reached Brian.

---

### 2. Acknowledgment Discipline Fixed
**File:** `production_reactions.py`, function `react_to_alert()`

**Before:**
```python
fix_worked = reaction["fix"]()
mark_alert_acknowledged(conn, alert_id)  # ALWAYS marked acknowledged

if fix_worked is False:
    if reaction["escalate_after_minutes"] == 0:
        escalate_to_brian(conn, alert)
    else:
        print(f"  → Will escalate after {reaction['escalate_after_minutes']} min if not resolved")
```

**After:**
```python
fix_worked = reaction["fix"]()

if fix_worked is False:
    if reaction["escalate_after_minutes"] == 0:
        mark_alert_acknowledged(conn, alert_id)
        escalate_to_brian(conn, alert)
    else:
        # Deferred escalation — leave unacknowledged so next run retries
        print(f"  → Will escalate after {reaction['escalate_after_minutes']} min if not resolved")
else:
    # Fix worked — mark acknowledged
    mark_alert_acknowledged(conn, alert_id)
```

**Why:** Deferred alerts (e.g., email enrichment, 60 min escalation) were being marked acknowledged even when the fix failed, removing them from future reaction runs permanently.

---

### 3. MSV pgrep Pattern Updated
**File:** `production_reactions.py`, function `restart_msv_lookup()`

**Before:**
```python
r = subprocess.run(["pgrep", "-f", "msv_scraper|verified_msv_scraper"], ...)
```

**After:**
```python
r = subprocess.run(["pgrep", "-f", "msv_scraper|verified_msv_scraper|thatsthem_scraper"], ...)
```

**Why:** Actual MSV scraper processes run as `thatsthem_scraper.py` (3 systemd services) + `verified_msv_scraper.py --id N` (8 instances). The old pattern missed the 3 thatsthem processes entirely.

---

### 4. oliabo_signups Immediate Escalation
**File:** `production_reactions.py`, reactions dict

**Before:**
```python
"oliabo_signups.personal_signups_hourly": {
    "fix": check_oliabo_pipeline,
    "escalate_after_minutes": 30,
    "description": "Oliabo personal signups below hourly pace",
},
```

**After:**
```python
"oliabo_signups.personal_signups_hourly": {
    "fix": check_oliabo_pipeline,
    "escalate_after_minutes": 0,  # Immediate escalate
    "description": "Oliabo personal signups below hourly pace",
},
```

**Why:** Zero personal signups = zero revenue from primary MLM channel. This is a critical business KPI, not a transient pipeline delay. It must escalate immediately to Brian.

---

## Verification

Ran ad-hoc verification script against live DB and source:
```
✓ escalate_to_brian inserts into successbrian_outbox with priority=1
✓ Deferred alerts leave acknowledged=false (source logic verified)
✓ Immediate escalation marks acknowledged=true (source logic verified)
✓ MSV pgrep pattern includes thatsthem_scraper
✓ oliabo_signups.personal_signups_hourly escalates immediately
```

All 5 checks passed.

## Files Modified
- `/home/successbrian/.hermes/scripts/production_reactions.py` (main script)

## Related Alerts Fixed
- `revenue.revenue_hour` — now escalates via outbox (previously silent)
- `oliabo_signups.personal_signups_hourly` — now immediate escalate (was 30 min deferred)
- `msv_pipeline.msv_lookup_throughput` — now restarts correct processes (thatsthem_scraper)
- `vera_enricher.vera_throughput` — unchanged (already working)
- `oliabo_leads.leads_with_email_hour` — deferred correctly (60 min, stays unacknowledged)

## Operational Impact
Before: Revenue zero alerts silently accumulated in `production_alerts` table, never reaching Brian. Oliabo signup alerts deferred 30 min despite being critical. MSV restarts missed 3/11 scraper processes.

After: Revenue alerts hit Brian's Telegram within seconds. Zero signups = immediate escalation. MSV restarts hit all 11 scraper processes. Deferred alerts retry on next cron cycle.