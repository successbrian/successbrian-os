---
name: environment-discovery
description: "Systematically discover what agents, services, daemons, and processes are running on any node in the ecosystem. Multi-tool reconnaissance — Hermes/OpenClaw/arbitrary processes."
version: 1.2.0
author: Altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [discovery, reconnaissance, inventory, services, processes, agents]
    related_skills: [codebase-inspection]
triggers:
  - "how many agents are on X"
  - "what's running on X"
  - "list all agents"
  - "environment check"
  - "system inventory"
  - "what services are active"
  - "find machines"
  - "list all nodes"
  - "show me the fleet"
  - "node inventory"
prerequisites:
  commands: [hostname, ps, systemctl, lsof]
---

# Environment Discovery — Agent & Service Reconnaissance

When you land on a node (or a user asks "what's running here?"), use this
systematic multi-tool pipeline to build a complete picture of running agents,
services, daemons, and supporting infrastructure.

## The Discovery Pipeline

### 0. Start with Documented Sources — Before Probing Anything

Before pinging hosts, scanning networks, or checking daemons, ask: **is this architecture already documented somewhere?**

Check these first — they're the source of truth and save you from guessing:

```bash
# 0a. PostgreSQL — ecosystem databases (machine inventory, GPU plans, knowledge)
sudo -u postgres psql -d ecosystem_central -c "SELECT id,machine_name,chassis_type,cpu,ram_gb,notes FROM ai_machines ORDER BY id;" 2>/dev/null
sudo -u postgres psql -d ecosystem_central -c "SELECT * FROM gpu_recommendations;" 2>/dev/null

# 0b. AnythingLLM workspaces — architecture docs, plans, specs
curl -s http://localhost:3001/api/workspaces | python3 -m json.tool 2>/dev/null

# 0c. Local config files and directories that may reference nodes
cat /etc/hosts 2>/dev/null | grep -i fox
ls ~/.openclaw/workspace/successbrianos/ 2>/dev/null
```

**Why this matters:** The user's architecture is often recorded in databases
(ai_machines, gpu_recommendations) or AnythingLLM workspaces **before any node
is deployed or connected to the network**. A machine like "Foxtrot F12" may
be fully catalogued in PostgreSQL but sitting in a box unconnected. Probing
the network first makes you look for something that's documented but not
deployed yet — wasting time and looking wrong.

### 1. Identity First — Where Am I?

Always confirm the node's identity before scanning:

```bash
hostname
echo "---"
ip addr show | grep -E 'inet ' | grep -v 127.0.0.1
```

This establishes which node you're on (k11-alpha, gamma, zero, etc.) and its
network addresses (LAN, Tailscale, Docker bridges).

### 2. Agent Processes — Who's Running Right Now

**Hermes / Python agents** (the core fleet):
```bash
ps aux | grep -i hermes | grep -v grep
```

**Other interesting processes** (OpenClaw, custom agents, background workers):
```bash
ps aux | grep -E 'openclaw|agent|bot|worker|gateway' | grep -v grep | grep -v 'hermes chat'
```

The key signal: `? Ssl` (system service listening), `Sl+` (foreground chat),
`Ss` (idle daemon). OpenClaw processes are Node.js (`node ... openclaw`),
Hermes agents are Python.

### 3. System Services — What's Registered as a Daemon

```bash
systemctl list-units --type=service --state=running | grep -E 'hermes|openclaw|oliabo|lyra|agent|bot|scraper|gateway'
```

Then expand to everything running for a full picture:
```bash
systemctl list-units --type=service --state=running | head -40
```

Look for patterns:
- `hermes-gateway-*` → Hermes Agent gateways
- `*-agent.service` → OpenClaw or custom agents
- `*-prospector.service` → lead/event hunting agents
- `*-rsvp.service` → API endpoints
- `anythingllm-*` → AnythingLLM stack
- `lyra-*` → Lyra agent

### 4. Network Listeners — What's Serving

```bash
lsof -i -P -n 2>/dev/null | grep LISTEN
```

Key ports to note:
- `3001` → AnythingLLM
- `5432` → PostgreSQL
- `18789` → OpenClaw gateway (default)
- `18087` → A2A hub (Node Zero)
- `12000-12200` → Ollama model servers

### 5. Hermes Profile Inventory — Available Agent Configs

```bash
hermes --version 2>/dev/null
echo "---"
ls ~/.hermes/profiles/ 2>/dev/null
echo "---"
cat ~/.hermes/config.yaml 2>/dev/null | head -5
```

This reveals which agent personas exist (even if not currently running) and
the active config:

```bash
for p in ~/.hermes/profiles/*/; do
  name=$(basename "$p")
  config="$p/config.yaml"
  [ -f "$config" ] && echo "=== $name ===" && head -5 "$config"
done
```

### 6. OpenClaw / Custom Agent Workspaces

OpenClaw agents each have their own workspace directory:

```bash
ls ~/.openclaw/workspace/ 2>/dev/null
```

Each subdirectory with an `AGENT.md`, `IDENTITY.md`, or `*_agent.py` is a
running or configured agent. Check their identity files:

```bash
for d in ~/.openclaw/workspace/*/; do
  ident="$d/IDENTITY.md"
  [ -f "$ident" ] && echo "=== $(basename $d) ===" && head -5 "$ident"
done
```

### 7. A2A Hub Discovery — Agents Registered on the Mesh

If an A2A (Agent-to-Agent) JSON-RPC hub is running in the ecosystem, agents
may be registered there without visible local processes (remote agents, sleeping
agents, cross-node services). Query the hub:

```
curl -s -X POST http://<hub-ip>:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'

curl -s -X POST http://<hub-ip>:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"hub/status","id":1}'
```

The hub report shows agents that may be on different nodes with different
activity states. Distinguish **registered** (exists in hub DB) from **active**
(recent heartbeat) from **visible locally** (process on this node). An agent can
be in any combination of these states.

Common hub in this ecosystem: Node Zero at `100.118.196.66:18087`.
See the `a2a-communication` skill for the full bridge/inbox pattern.

### 8. Cross-Reference — Build the Agent Map

Combine all sources into a consolidated picture:

| Source | What It Reveals |
|--------|----------------|
| `ps aux` | Active processes right now |
| `systemctl` | Registered daemons (start on boot) |
| `lsof` | Network services actively listening |
| `hermes profiles` | Agent configurations available |
| OpenClaw workspaces | Self-contained agent apps |

### 9. Remote Node SSH Access — Discovering Nodes Across the Tailnet

For nodes not on the current machine, use Tailscale or sshpass:

```bash
# List all Tailscale nodes visible from this tailnet
tailscale status

# If you find a candidate node (e.g. foxtrot4 at 100.74.113.109):
# SSH with password (requires sshpass installed via apt)
sshpass -p "<password>" ssh <user>@<tailscale-ip> "hostname && whoami && uname -a"

# SSH with key (after key exchange):
ssh <user>@<tailscale-ip> "hostname && whoami"
```

**Known access patterns in this ecosystem:**
- **Foxtrot4** (`100.74.113.109`): user `foxtrot4`, password `foxtrot4`
- Other Foxtrot/Hotel nodes: check `ai_machines` table in `ecosystem_central` PG database

**Known host key setup (one-time):**
```bash
ssh-keyscan -H <tailscale-ip> >> ~/.ssh/known_hosts
```

### 10. Cross-Reference PG Machine Inventory with Remote Nodes

The `ecosystem_central` DB's `ai_machines` table is the source of truth for machine inventory.
After discovering a node via Tailscale or SSH, cross-reference it:

```bash
sudo -u postgres psql -d ecosystem_central -c \
  "SELECT id, machine_name, chassis_type, cpu, ram_gb, notes \
   FROM ai_machines \
   WHERE machine_name ILIKE '%foxtrot%' \
      OR machine_name ILIKE '%hotel%' \
   ORDER BY id;"
```

**Node classification (from `ai_machines` + notes):**

| Class | Hardware | Role | IP Profile |
|-------|----------|------|------------|
| **Foxtrot(n)** | DDR4 machines | CPU inference workhorses | Scattered (different IPs) |
| **Hotel(n)** | DDR3 machines | Scraping, n8n, DB, WordPress, web hosting | Same residential IP as Alpha |
| **Node Alpha** (K11-Alpha) | Ryzen 9 8945HS, 90GB | Heavy lifting, Android VMs, main workstation | Residential |
| **Node Zero** (VPS) | 100.118.196.66 | A2A hub, orchestration, SearXNG, internal DB | Data center (get blocked) |
| **Gamma** | instantlyclaw.com | Unreliable, don't depend on it | Mixed |

## Common Patterns in This Ecosystem

- **Hermes Agents** — Python-based, `hermes chat` or `hermes gateway run`.
  Gateways run as `hermes-gateway-<name>.service`.
- **OpenClaw Agents** — Node.js-based, each has a directory under
  `~/.openclaw/workspace/` with `AGENT.md` and `IDENTITY.md`.
- **Python daemon agents** — Standalone `*_agent.py` scripts registered as
  systemd services or run as background processes.
- **FastAPI services** — Python web services (RSVP, site, API bridges).

## Pitfalls

1. **Don't grep too broadly** — `ps aux | grep agent` catches a ton of noise
   (ssh-agent, gnome-keyring-daemon, etc.). Always pipe through a second grep
   `| grep -v ssh | grep -v gnome` or use `| grep -iE 'hermes|openclaw|lyra'`.
2. **Profiles != running agents** — `ls ~/.hermes/profiles/` shows what *could*
   run, not what *is* running. Always verify with `ps` or `systemctl`.
3. **systemctl shows services that may not be active** — add `--state=running`
   to filter. Without it you get everything installed, including dead services.
4. **lsof requires sudo for some PIDs** — run without sudo first (shows your
   processes), use sudo only if you need system processes and have it.
5. **OpenClaw gateway port varies** — check `~/.openclaw/config.yaml` or
   `ps aux | grep openclaw` to find the actual port. Default is 18789.
7. **Session-specific agents** — a `hermes chat` session won't show in
   systemctl. It's a foreground process under `ps`. Don't confuse transient
   chat sessions with permanent gateway agents.
8. **Don't skip Step 0 (documented sources)** — the user's architecture data
   often lives in PostgreSQL tables (`ai_machines`, `gpu_recommendations`,
   `ecosystem_knowledge`) or AnythingLLM workspaces before any node hits
   the network. Jumping straight to network probing (ping, Tailscale, lsof)
   makes you look for nodes that are catalogued but not deployed, wasting
   time and making you look uninformed.
