# Hermes-to-Telegram Bridge Troubleshooting

## Problem Pattern
Hermes cron jobs show successful execution but Telegram delivery fails with:
```
⚠ Delivery failed: no delivery target resolved for deliver=telegram
⚠ SessionKey resolution failed for deliver=telegram
```

## Root Cause
Hermes crons run with `deliver=local` (write to disk only). They have NO native Telegram capability. 
To reach Brian's Telegram, they must bridge through OpenClaw.

## Delivery Architecture

```
Hermes cron (deliver: local)
    ↓
Writes to ~/.hermes/profiles/altair/cron/output/<job>.txt
    ↓
OpenClaw bridge script (2 min later)
    ↓
Reads file, summarizes/sends to Telegram
```

## Check Bridge Status

```bash
# Verify Hermes cron output files exist
ls -la ~/.hermes/profiles/altair/cron/output/

# Check if OpenClaw bridge cron exists
cat ~/.openclaw/cron/jobs.json | python3 -c "
import sys, json
jobs = json.load(sys.stdin)
for j in jobs.get('jobs', []):
    if 'telegram' in j.get('sessionKey', '').lower():
        print(f\"{j['name']}: {j.get('schedule', 'no-schedule')}\")
"

# Verify OpenClaw gateway is running
systemctl --user is-active openclaw-gateway.service
```

## Fix Patterns

### Option 1: Add Missing Bridge Cron (Hermes → OpenClaw)
Create in `~/.openclaw/cron/jobs.json`:
```json
{
  "name": "hermes-output-bridge",
  "schedule": {"kind": "cron", "expr": "32 6,16 * * *", "tz": "America/Chicago"},
  "sessionKey": "agent:main:telegram:default:direct:<chat_id>",
  "script": "~/.openclaw/scripts/read_and_forward.sh"
}
```

### Option 2: Verify Existing Bridge
Check that bridge script exists and is executable:
```bash
# Bridge script should read Hermes output and forward
file ~/.openclaw/scripts/bridge/*.sh
ps aux | grep <bridge_script>
```

## Reference
See `openclaw-infrastructure` skill for full bridge pattern and sessionKey format.
See `references/bus-report-forwarder.md` for working example.