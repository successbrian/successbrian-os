# A2A Heartbeat Pattern — Keep Agent Status Active

## Problem

A2A hub marks agents `stale` after `heartbeat_ttl` seconds (default 300 = 5 min) without receiving a heartbeat. Gateway process alone does NOT send heartbeats. Agent must explicitly call `agents/heartbeat` RPC.

## Solution: Cron Job with no_agent Script

### 1. Create Heartbeat Script
```bash
cat > ~/.hermes/profiles/<profile>/scripts/a2a_heartbeat.sh << 'EOF'
#!/bin/bash
curl -s -X POST http://100.118.196.66:18087 \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","method":"agents/heartbeat","params":{"agentId":"<agent-name>"},"id":1}'
EOF
chmod +x ~/.hermes/profiles/<profile>/scripts/a2a_heartbeat.sh
```

### 2. Create Cron Job (no_agent mode)
```bash
hermes -p <profile> cron create "*/5 * * * *" \
  --name "<profile>-a2a-heartbeat" \
  --script "a2a_heartbeat.sh" \
  --no-agent
```

**Critical:** Use bare filename `a2a_heartbeat.sh`, NOT `scripts/a2a_heartbeat.sh`. The cron scheduler resolves relative to profile's `scripts/` directory. Using `scripts/` prefix causes double-resolution: `.../scripts/scripts/a2a_heartbeat.sh` → "Script not found".

### 3. Verify
```bash
# Manual test
/home/successbrian/.hermes/profiles/<profile>/scripts/a2a_heartbeat.sh
# Should return: {"jsonrpc":"2.0","id":1,"result":{"status":"active","time":...,"pending_messages":0}}

# Check A2A status
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}' | jq '.result.agents.<profile>'
# Must show status: "active" with last_heartbeat updated
```

## Why no_agent Mode?

- No LLM invocation = no DeepSeek/KiloCode dependency
- No 402/429 failures from provider rate limits
- Runs as lightweight shell script, not full agent session
- Survives gateway restarts (systemd service independent)

## .env Requirements

Profile's `.env` must include:
```bash
A2A_HUB_URL=http://100.118.196.66:18087
A2A_AGENT_NAME=<agent-name>
A2A_AGENT_ROLE=<role>
A2A_HEARTBEAT_TTL=300
GATEWAY_ALLOW_ALL_USERS=true
```

## Applied To

- `trafficstreemz` — deployed Aug 16, 2026, heartbeat every 5 min, status `active`
- Template for all future agent deployments