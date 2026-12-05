# Hermes DeepSeek 402 Error Fix Pattern (Learned Sep 2026)

## Problem
Hermes cron jobs failing with "RuntimeError: HTTP 402: Insufficient Balance" and agent logs showing "Non-retryable client error: Error code: 402" indicate DeepSeek API quota exhaustion.

## Root Cause Analysis (Sep 2026 Incident)
1. Oliabo-lead gateway was configured with:
   - Primary model: `poolside/laguna-m.1:free` (non-existent model name)
   - Fallback provider: `deepseek` 
   - DeepSeek API key had $0 balance (exhausted)
2. Every agent-based cron job failed with HTTP 402 because:
   - Primary model didn't exist → fell back to DeepSeek
   - DeepSeek was exhausted → returned 402
   - No further fallbacks configured → hard failure

## Diagnostic Steps

### 1. Identify Affected Profile
Check which Hermes profile's gateway is showing 402 errors:
```bash
# Look for DeepSeek 402 cascade alerts
grep -r "DeepSeek 402" /home/successbrian/.hermes/profiles/*/logs/ --include="*.log" | head -5

# Check knowledge_bridge for alerts from oliabo-lead
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT id, sender, subject, created_at 
FROM altair.knowledge_bridge 
WHERE sender = 'oliabo-lead' 
  AND subject ILIKE '%402%'
ORDER BY created_at DESC LIMIT 5;"
```

### 2. Diagnose Configuration
For the affected profile (e.g., oliabo-lead):
```bash
# Check active config
HERMES_HOME=/home/successbrian/.hermes-oliabo-lead hermes config get model

# Check auth.json for DeepSeek status
cat /home/successbrian/.hermes-oliabo-lead/auth.json | grep -A5 -B5 '"deepseek"'

# Verify which config files are being used
ls -la /home/successbrian/.hermes-oliabo-lead/ | grep config
ls -la /home/successbrian/.hermes-oliabo-lead/profiles/oliabo-lead/ | grep config
ls -la /home/successbrian/.hermes/profiles/oliabo-lead/ | grep config
```

### 3. Identify the Specific Failure Pattern
In this incident, the global config in `.hermes-oliabo-lead/config.yaml` was being used (not the profile-specific one), and it had:
```yaml
model:
  api_key: ''
  base_url: https://api.deepseek.com/v1
  default: deepseek-v4-pro  # This model exists but key was exhausted
  provider: deepseek
providers: {}
fallback_providers:
- deepseek  # Circular fallback to same exhausted service!
```

## Fix Procedure

### 1. Patch Configuration to Use Kilocode/Free
```bash
# Backup original
cp /home/successbrian/.hermes-oliabo-lead/config.yaml /home/successbrian/.hermes-oliabo-lead/config.yaml.bak

# Apply fix
yq eval '
.model.api_key = "" |
.model.base_url = "https://api.kilo.ai/api/gateway" |
.model.default = "kilo-auto/free" |
.model.provider = "kilocode" |
.model.reasoning = "" |
.providers = {} |
.fallback_providers = []' 
/home/successbrian/.hermes-oliabo-lead/config.yaml > /tmp/config.yaml && mv /tmp/config.yaml /home/successbrian/.hermes-oliabo-lead/config.yaml
```

Alternative manual patch:
```yaml
model:
  api_key: ''
  base_url: https://api.kilo.ai/api/gateway
  default: kilo-auto/free
  provider: kilocode
  reasoning: ''
providers: {}
fallback_providers: []
```

### 2. Restart Gateway Service
```bash
systemctl restart hermes-gateway-oliabo-lead.service
# Verify it's running with new config
systemctl status hermes-gateway-oliabo-lead.service | head -10
```

### 3. Verify Fix
```bash
# Check new config is active
HERMES_HOME=/home/successbrian/.hermes-oliabo-lead hermes config get model

# Check cron jobs are now running (not failing with 402)
HERMES_HOME=/home/successbrian/.hermes-oliabo-lead hermes cron list --profile oliabo-lead | grep -E 'route-oliabo|route-scout'

# Check executions DB for successful completions
sqlite3 /home/successbrian/.hermes-oliabo-lead/profiles/oliabo-lead/cron/executions.db "
SELECT job_id, status, claimed_at, finished_at 
FROM executions 
WHERE job_id IN ('d8fb2dfbb6b6', '59766670617c', 'a6bbcf0cb6a1')
ORDER BY claimed_at DESC LIMIT 5;"

# Verify no new 402 errors in logs
journalctl -u hermes-gateway-oliabo-lead.service --since '10 minutes ago' | grep -i '402\|insufficient' || echo "No 402 errors found"
```

## Verification of Actual Work Completion
After fix, confirm that the routing scripts actually completed work:
```bash
# Check that oliabo_zoom pipeline got new leads (indicates routing worked)
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U successbrian -d people_unified -c "
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_zoom';
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_zoom_active';
"

# Check that personal signups table is still 0 (expected - this tracks actual purchases, not prospects)
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT COUNT(*) AS total_enrollments FROM public.oliabo_pipelines;
SELECT COUNT(*) AS recent_7d FROM public.oliabo_pipelines WHERE enrolled_at >= NOW() - INTERVAL '7 days';
"
```

## Prevention & Monitoring

### 1. Add to Regular Checks
Include DeepSeek balance check in regular infrastructure monitoring:
```bash
# Check auth.json for DeepSeek status weekly
grep -A10 '"deepseek"' /home/successbrian/.hermes-oliabo-lead/auth.json
```

### 2. Consider Permanent Fallback Strategy
For critical profiles like oliabo-lead, consider making kilocode/free the permanent primary since:
- It's reliably free (no API key needed)
- Has good model variety
- Avoids external API quota issues entirely
- Only use DeepSeek as secondary for specific tasks requiring its strengths

### 3. Document the Fix
Create a knowledge base article for future reference:
- Root cause: Non-existent primary model + circular fallback to exhausted service
- Fix: Switch to reliable free tier (kilocode) with no fallbacks
- Verification: Cron jobs complete successfully, actual work gets done