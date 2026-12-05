# All-Zero Cascade Checklist

**When ALL critical metrics hit zero simultaneously**, run this checklist before per-pipeline diagnostics. Systemic causes account for ~80% of all-zero events.

## Step 1: API Key Check (30 seconds)

```bash
echo "DEEPSEEK key length: ${#DEEPSEEK_API_KEY}"
# Length 0 = key not configured at all → Brian needs to set it

curl -s -m 10 -H "Authorization: Bearer $DEEPSEEK_API_KEY" https://api.deepseek.com/user/balance
# HTTP 200 + balance data → valid key (check if negative)
# HTTP 401/403 + authentication_error → key ROTATED, needs NEW key
# Negative balance → fund existing key at platform.deepseek.com/account
```

**Three recovery paths:**
| State | Diagnosis | Fix |
|-------|-----------|-----|
| Empty env var (length 0) | Key wiped/never set | Brian sets env var |
| Negative balance | Key valid, no credit | Top up at platform.deepseek.com |
| Auth failure (401/403) | Key revoked/rotated | Provision NEW key, invalidate old |

## Step 2: Service Status Check (30 seconds)

```bash
# Check BOTH enabled and active — they are different states
systemctl is-enabled email-tracker.service
systemctl is-active email-tracker.service
# DISABLED + INACTIVE → needs enable AND start
# ACTIVE + INACTIVE → needs start only

# Repeat for: msv-enrichment.service, vera-enricher.service
```

## Step 3: Last Activity Timestamps (30 seconds)

```sql
-- Email tracking dead?
SELECT max(created_at) FROM people.email_tracking;

-- Oliabo enrollment funnel dead?
SELECT max(enrolled_at) FROM oliabo_pipelines WHERE enrolled_by_user_id = 2;

-- Vera task creation dead?
SELECT count(*) FROM pipeline.tasks WHERE task_type='vera_enrich' AND status='pending';
```

If any timestamp is days/weeks old → pipeline dead, not just slow.

## Decision Matrix

| Step 1 | Step 2 | Step 3 | Action |
|--------|--------|--------|--------|
| Empty/Dead key | Any | Any | Restore key → cascade fixes vera, email, revenue |
| Key OK | Service DISABLED | Any | Enable + start service → cascade fixes downstream |
| Key OK | All active | Last activity old | Per-pipeline diagnostics (real issue, not systemic) |
| Key OK | All active | Recent activity | Check production_hourly for actual values, may be false zero |

## Confirmed Instance

**2026-09-19 01:23 CDT**: All 4 critical metrics zero. Root cause chain: (1) DEEPSEEK_API_KEY length 0 → Vera idle → email pipeline stalled → revenue zero. Service was active but key was missing. Fix: restore key, then cascade recovery.
