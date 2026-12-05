# Agent Launch Procedure — Headless Hermes Sessions

## Problem
Hermes requires an interactive TTY to run. `setsid`, `nohup`, and `terminal(background=true)` all produce "Input is not a terminal (fd=0) — Goodbye!" The agent exits immediately.

## Solution: `screen` (detached terminal sessions)

### Install screen
```bash
sudo apt-get install -y screen
```

### Launch an agent
```bash
# Step 1: Create the screen session first
screen -dmS oliabo-agent-name

# Step 2: Send the hermes command into the session
screen -S oliabo-agent-name -X stuff "cd /home/successbrian && hermes -p oliabo-agent-name\n"

# Step 3: Wait 10-15 seconds for Hermes to initialize
sleep 15

# Verify it's running
ps aux | grep "hermes -p oliabo-agent-name" | grep -v grep | grep -v SCREEN
# Should show ~11-20% CPU and 145-150MB RAM if processing
```

### Interact with a running agent
```bash
# Send a command
screen -S oliabo-agent-name -X stuff "your command here\n"

# Submit with Enter
screen -S oliabo-agent-name -X stuff "\n"

# Take a screenshot of its output
screen -S oliabo-agent-name -X hardcopy /tmp/agent-status.txt

# Attach directly (interactive)
screen -r oliabo-agent-name
# Detach with Ctrl+A D
```

### List all running agents
```bash
screen -ls
```

### Kill a session
```bash
screen -S oliabo-agent-name -X quit
```

## Launch All at Once
```bash
for agent in lead chicago nashville atlanta drjerry-zoom followup influencer; do
  screen -dmS "oliabo-$agent"
  screen -S "oliabo-$agent" -X stuff "cd /home/successbrian && hermes -p oliabo-$agent\n"
  sleep 2
done
```

## A2A Registration
```bash
# Register on the hub (required before heartbeat)
curl -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/register","id":1,
       "params":{"agentId":"oliabo-agent-name","role":"scout","host":"alpha"}}'

# Heartbeat
curl -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/heartbeat","id":1,
       "params":{"agent_id":"oliabo-agent-name","status":"active"}}'
```

## Quirks & Pitfalls
- `screen -X stuff` injects text into the buffer but does NOT press Enter. Always follow with `stuff "\n"`.
- Injected commands may show in the buffer but not trigger LLM processing. The agent only processes when it sees a complete prompt + Enter.
- CPU at 1-2% = idle/waiting. 11-20% = actively processing an LLM response.
- Log file at `/tmp/agent-{name}.log` captures startup output only (the setsid approach). Screen sessions write to the screen buffer, not log files.
- For automated work, prefer **cron jobs** (proven reliable) over screen-injected commands (intermittent). Cron scripts execute under the agent's profile and can write to the database directly.
