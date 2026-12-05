---
name: alert-resolution-tracking
description: "Track, auto-resolve, and clean up alerts across knowledge_bridge, agent_dreams, and question_engine when issues are fixed."
tags: [monitoring, alerting, resolution-tracking, self-healing]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Alert Resolution Tracking System

## Purpose

When an issue is detected and auto-fixed (via fix-registry, lyra-auto-healing, etc.), the original alert remains in the communication channels (knowledge_bridge, agent_dreams, question_engine) indefinitely. This creates alert fatigue and false-positive noise.

This skill provides a systematic way to:
1. **Mark alerts as resolved** when the fix is confirmed working
2. **Auto-cleanup resolved alerts** after a configurable retention period
3. **Prevent duplicate alerts** for the same root cause
4. **Give Brian visibility** into what was fixed without manual intervention

---

## Core Concepts

### Alert Lifecycle

```
DETECTED -> ACTIVE -> FIXING -> VERIFIED -> RESOLVED -> ARCHIVED -> PURGED
              |         |         |
              |         |         +-- Auto-resolution triggered by fix-registry
              |         +-- Fix applied, health checks passing
              +-- Initial detection (Lyra, spotcheck, etc.)
```

### Resolution Triggers

| Trigger | Source | Action |
|---------|--------|--------|
| Fix successfully applied + health check passes | fix-registry, lyra-auto-healing | Auto-resolve matching alerts |
| Manual Brian approval | Brian decision | Mark resolved |
| Time-based expiry (no recurrence) | System | Auto-archive after 24h |
| Duplicate detection | Deduplication system | Merge into original, mark duplicate resolved |

---

## Implementation

### 1. Resolution Tracking Table

```sql
-- In altair schema (ecosystem_central)
CREATE TABLE IF NOT EXISTS altair.alert_resolutions (
    id BIGSERIAL PRIMARY KEY,
    alert_source TEXT NOT NULL,           -- 'knowledge_bridge', 'agent_dreams', 'question_engine', 'msv_spotchecks'
    alert_id BIGINT NOT NULL,             -- ID in source table
    alert_fingerprint TEXT NOT NULL,      -- Hash of key identifying fields for dedup
    root_cause_category TEXT,             -- From lyra classification or fix-registry
    detected_at TIMESTAMPTZ NOT NULL,
    fix_applied_at TIMESTAMPTZ,
    fix_type TEXT,                        -- 'auto', 'manual', 'script'
    fix_details JSONB,                    -- What was done
    verification_checks JSONB,            -- What confirmed the fix
    resolved_at TIMESTAMPTZ,
    resolved_by TEXT,                     -- 'system', 'altair', 'brian', 'lyra'
    status TEXT NOT NULL DEFAULT 'active', -- 'active', 'fixing', 'verified', 'resolved', 'archived'
    recurrence_count INTEGER DEFAULT 0,   -- Times this same issue recurred
    last_recurrence_at TIMESTAMPTZ,
    notes TEXT,
    
    -- Constraints
    CONSTRAINT valid_status CHECK (status IN ('active','fixing','verified','resolved','archived')),
    CONSTRAINT valid_fix_type CHECK (fix_type IN ('auto','manual','script','none')),
    CONSTRAINT valid_source CHECK (alert_source IN ('knowledge_bridge','agent_dreams','question_engine','msv_spotchecks','lyra_issues'))
);

CREATE INDEX idx_alert_resolutions_fingerprint ON altair.alert_resolutions (alert_fingerprint);
CREATE INDEX idx_alert_resolutions_status ON altair.alert_resolutions (status);
CREATE INDEX idx_alert_resolutions_detected ON altair.alert_resolutions (detected_at DESC);
CREATE INDEX idx_alert_resolutions_resolved ON altair.alert_resolutions (resolved_at DESC);
```

### 2. Resolution Functions

```python
# /home/successbrian/scripts/alert_resolution.py

import psycopg2
import hashlib
import json
from datetime import datetime, timedelta

ECOSYSTEM_DSN = "host=/var/run/postgresql dbname=ecosystem_central user=successbrian"

def compute_fingerprint(source, alert_data):
    """Generate a stable fingerprint for deduplication."""
    if source == 'knowledge_bridge':
        key = f"{alert_data.get('sender','')}|{alert_data.get('target','')}|{alert_data.get('subject','')}|{str(alert_data.get('body',''))[:200]}"
    elif source == 'agent_dreams':
        key = f"{alert_data.get('agent_name','')}|{alert_data.get('dream_type','')}|{alert_data.get('summary','')[:200]}"
    elif source == 'msv_spotchecks':
        key = f"msv_spotcheck|{alert_data.get('overall','')}|{str(alert_data.get('zero_write_metrics',[]))}"
    else:
        key = json.dumps(alert_data, sort_keys=True)[:500]
    return hashlib.sha256(key.encode()).hexdigest()[:32]

def find_matching_alert(fingerprint, max_age_hours=24):
    """Find existing active alert with same fingerprint."""
    with psycopg2.connect(ECOSYSTEM_DSN) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, alert_source, alert_id, status, detected_at, recurrence_count
                FROM altair.alert_resolutions
                WHERE alert_fingerprint = %s
                  AND status IN ('active', 'fixing', 'verified')
                  AND detected_at > NOW() - INTERVAL '%s hours'
                ORDER BY detected_at DESC LIMIT 1
            """, (fingerprint, max_age_hours))
            return cur.fetchone()

def register_alert(source, alert_id, alert_data, category=None):
    """Register a new alert or increment recurrence of existing."""
    fingerprint = compute_fingerprint(source, alert_data)
    existing = find_matching_alert(fingerprint)
    
    with psycopg2.connect(ECOSYSTEM_DSN) as conn:
        with conn.cursor() as cur:
            if existing:
                cur.execute("""
                    UPDATE altair.alert_resolutions
                    SET recurrence_count = recurrence_count + 1,
                        last_recurrence_at = NOW()
                    WHERE id = %s
                """, (existing[0],))
                return existing[0], True
            else:
                cur.execute("""
                    INSERT INTO altair.alert_resolutions
                    (alert_source, alert_id, alert_fingerprint, root_cause_category, 
                     detected_at, status)
                    VALUES (%s, %s, %s, %s, NOW(), 'active')
                    RETURNING id
                """, (source, alert_id, fingerprint, category))
                conn.commit()
                return cur.fetchone()[0], False

def resolve_alert(fingerprint, fix_type, fix_details, verification_checks, resolved_by='system'):
    """Mark alert as resolved after fix verification."""
    with psycopg2.connect(ECOSYSTEM_DSN) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE altair.alert_resolutions
                SET status = 'verified',
                    fix_applied_at = NOW(),
                    fix_type = %s,
                    fix_details = %s,
                    verification_checks = %s,
                    resolved_by = %s
                WHERE alert_fingerprint = %s
                  AND status IN ('active', 'fixing')
                RETURNING id
            """, (fix_type, json.dumps(fix_details), json.dumps(verification_checks), 
                  resolved_by, fingerprint))
            result = cur.fetchone()
            if result:
                cur.execute("""
                    UPDATE altair.alert_resolutions
                    SET status = 'resolved',
                        resolved_at = NOW()
                    WHERE id = %s
                """, (result[0],))
                conn.commit()
                return result[0]
    return None

def archive_old_resolved(retention_days=7):
    """Move resolved alerts to archived status."""
    with psycopg2.connect(ECOSYSTEM_DSN) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE altair.alert_resolutions
                SET status = 'archived'
                WHERE status = 'resolved'
                  AND resolved_at < NOW() - INTERVAL '%s days'
            """, (retention_days,))
            conn.commit()
            return cur.rowcount

def purge_archived(retention_days=30):
    """Permanently delete old archived alerts."""
    with psycopg2.connect(ECOSYSTEM_DSN) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                DELETE FROM altair.alert_resolutions
                WHERE status = 'archived'
                  AND resolved_at < NOW() - INTERVAL '%s days'
            """, (retention_days,))
            conn.commit()
            return cur.rowcount

def get_active_alerts(source=None, category=None):
    """Get currently active alerts for dashboards."""
    with psycopg2.connect(ECOSYSTEM_DSN) as conn:
        with conn.cursor() as cur:
            query = """
                SELECT id, alert_source, alert_id, alert_fingerprint, root_cause_category,
                       detected_at, recurrence_count, last_recurrence_at, status
                FROM altair.alert_resolutions
                WHERE status IN ('active', 'fixing', 'verified')
            """
            params = []
            if source:
                query += " AND alert_source = %s"
                params.append(source)
            if category:
                query += " AND root_cause_category = %s"
                params.append(category)
            query += " ORDER BY detected_at DESC"
            cur.execute(query, params)
            return cur.fetchall()

def get_resolution_stats(hours=24):
    """Get resolution statistics for reporting."""
    with psycopg2.connect(ECOSYSTEM_DSN) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    COUNT(*) FILTER (WHERE status = 'active') as active,
                    COUNT(*) FILTER (WHERE status = 'fixing') as fixing,
                    COUNT(*) FILTER (WHERE status = 'verified') as verified,
                    COUNT(*) FILTER (WHERE status = 'resolved') as resolved,
                    COUNT(*) FILTER (WHERE status = 'archived') as archived,
                    COUNT(*) FILTER (WHERE fix_type = 'auto') as auto_fixed,
                    COUNT(*) FILTER (WHERE fix_type = 'manual') as manual_fixed,
                    COUNT(*) FILTER (WHERE resolved_at > NOW() - INTERVAL '%s hours') as recent_resolutions
                FROM altair.alert_resolutions
                WHERE detected_at > NOW() - INTERVAL '%s hours'
            """, (hours, hours))
            return cur.fetchone()
```

---

## Integration Points

### 1. fix-registry Integration

When a fix is applied, the fix script should call `resolve_alert()`:

```bash
# In fix-registry pattern, after successful fix:
/usr/bin/python3 -c "
import sys
sys.path.append('/home/successbrian/scripts')
from alert_resolution import resolve_alert
resolve_alert(
    fingerprint='<computed-from-original-alert>',
    fix_type='auto',
    fix_details={'action': 'restarted vera_enricher', 'script': 'vera_enricher_restart.sh'},
    verification_checks={'vera_enricher_throughput': 150, 'health_check': 'passed'},
    resolved_by='system'
)
"
```

### 2. Lyra Auto-Healing Integration

Lyra's router should register alerts and resolve them:

```python
# In lyra_router.py route_batch()
from alert_resolution import register_alert, resolve_alert

# When detecting issue:
alert_id, is_recurrence = register_alert(
    source='knowledge_bridge',
    alert_id=kb_id,  # from INSERT RETURNING
    alert_data={'sender': 'lyra', 'target': 'altair', 'subject': subject, 'body': body},
    category=issue_category
)

# When fix applied (in lyra_pipeline_monitor.py):
resolve_alert(
    fingerprint=compute_fingerprint('knowledge_bridge', alert_data),
    fix_type='auto',
    fix_details={'action': 'systemctl restart vera_enricher'},
    verification_checks={'vera_throughput_1h': 120},
    resolved_by='lyra'
)
```

### 3. MSV Spotcheck Integration

```python
# In msv_spotcheck.py after alert determination:
from alert_resolution import register_alert

alert_id, is_recurrence = register_alert(
    source='msv_spotchecks',
    alert_id=spotcheck_db_id,  # from INSERT into altair.msv_spotchecks
    alert_data=results,
    category='pipeline_zero_output' if results['overall'] == 'critical' else 'data_write_degraded'
)
```

### 4. Cron Job for Cleanup

```bash
# Daily cleanup cron
0 3 * * * /usr/bin/python3 -c "
from alert_resolution import archive_old_resolved, purge_archived
archive_old_resolved(7)
purge_archived(30)
print('Alert resolution cleanup complete')
"
```

---

## Brian-Facing Output

### Daily Resolution Summary (via knowledge_bridge to Brian)

```python
def generate_resolution_summary():
    stats = get_resolution_stats(24)
    active = get_active_alerts()
    
    summary = {
        'period': 'last_24h',
        'stats': {
            'active': stats[0],
            'fixing': stats[1], 
            'verified': stats[2],
            'resolved': stats[3],
            'archived': stats[4],
            'auto_fixed': stats[5],
            'manual_fixed': stats[6]
        },
        'active_alerts': [
            {'fingerprint': a[3], 'category': a[4], 'detected': str(a[5]), 
             'recurrences': a[6], 'status': a[8]}
            for a in active[:10]
        ]
    }
    return summary
```

---

## Usage Patterns

### For Altair (Infrastructure Fixer)
```bash
# Check what's currently active
python3 -c "from alert_resolution import get_active_alerts; print(get_active_alerts())"

# Manually resolve an alert after verifying fix
python3 -c "
from alert_resolution import resolve_alert
resolve_alert('fingerprint-here', 'manual', 
              {'action': 'fixed index', 'query': 'CREATE INDEX...'},
              {'query_time_ms': 45}, 'altair')
"
```

### For Brian (Visibility)
- Daily summary via knowledge_bridge (target='brian', urgency='routine')
- On-demand: `python3 /home/successbrian/scripts/alert_resolution.py --summary`

### For Automated Systems
- Auto-register on detection
- Auto-resolve on verified fix
- Daily archive/purge cron

---

## Anti-Patterns Prevented

- Stale alerts in knowledge_bridge -- Now auto-resolved when fix verified
- Alert fatigue from duplicates -- Fingerprint-based dedup increments recurrence
- No visibility into what was fixed -- Resolution log with fix details + verification
- Brian woken for auto-fixed issues -- Only unresolved/recurring issues escalate
- False "all clear" when pipeline actually broken -- Resolution requires verified health checks

---

## Related Skills

- `fix-registry` -- Problem -> fix mapping (triggers resolution)
- `lyra-auto-healing` -- Watchdog that detects and routes issues (registers alerts)
- `sbos-24hr-monitor` -- MSV spotcheck (registers alerts)
- `production-alert-remediation` -- Diagnostic sequences (provides fix verification)

---

## Verification

```bash
# 1. Create table
psql -d ecosystem_central -f /home/successbrian/scripts/create_alert_resolutions_table.sql

# 2. Test registration
python3 -c "
from alert_resolution import register_alert
aid, rec = register_alert('knowledge_bridge', 12345, 
    {'sender':'lyra','target':'altair','subject':'test','body':'test body'},
    'service_down')
print(f'Alert ID: {aid}, Recurrence: {rec}')
"

# 3. Test resolution
python3 -c "
from alert_resolution import resolve_alert
resolve_alert('fingerprint-here', 'auto', 
              {'action': 'restarted service'},
              {'health_check': 'passed'}, 'system')
print('Resolved')
"

# 4. Check stats
python3 -c "from alert_resolution import get_resolution_stats; print(get_resolution_stats())"
```

---

## Files

| Path | Purpose |
|------|---------|
| `/home/successbrian/scripts/alert_resolution.py` | Core resolution functions |
| `/home/successbrian/scripts/create_alert_resolutions_table.sql` | SQL to create tracking table |
| `/home/successbrian/scripts/alert_resolution_cron.py` | Daily cleanup cron script |