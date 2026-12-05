# Node-to-Node Jump Architecture

**Updated Jul 26, 2026 — Node Echo replaces Node Zero.**

Two nodes (Alpha and Node Echo) watch each other's heartbeats on the A2A hub. If one goes silent, the survivor SSHs in and restarts the dead node's gateway. Like jumping a car — dead machine, bring it back to life from the live one.

## Why This Exists

The cron heartbeat watchdog covers scheduler freezes. But if a gateway crashes, a process hangs, or a machine goes partially dark, the scheduler can still be ticking while the agent is dead. The jump architecture catches node-level failures that the watchdog can't see.

## Architecture

```
A2A Hub (on Node Echo / X11SSL-F)
  ├── Mavity heartbeats (every 120s) — migrated from Node Zero
  ├── Altair heartbeats (every 120s) — on K11 Alpha
  ├── Lyra heartbeats (stale = needs jump) — migrated from K11 Alpha to Node Echo
  └── Meghan heartbeats — on K11 Alpha

Alpha checks: Mavity's heartbeat via A2A agents/list
  └── If stale >15min → SSH into Node Echo → restart her gateway

Node Echo checks: Altair's + Meghan's heartbeats via A2A agents/list
  └── If stale >15min → SSH into Alpha → restart dead gateway
```

## SSH Requirements

**Mutual key-based SSH in both directions:**

| Direction | Method | How |
|-----------|--------|-----|
| Alpha → Node Echo | Tailscale (new IP on Node Echo) | SSH key exchange |
| Node Echo → Alpha | Tailscale | SSH key exchange |

**Host keys must be approved** for both machines. Use `ssh-keygen -R <host>` if host key changes.

## What Gets Restarted

When a node is detected dead:

1. Check if the gateway process actually exists (`ps aux | grep "profile <name>.*gateway"`)
2. If dead: `hermes --profile <name> gateway run --replace`
3. Wait 10 seconds, verify process started
4. If process didn't start: escalate (A2A broadcast, or flag for Brian)

## Current State (Jul 26, 2026)

- Node Zero/VPS (100.118.196.66) is **decommissioned** — all services migrated to Node Echo
- Mavity migrated from Node Zero to Node Echo
- Lyra migrated from K11 Alpha to Node Echo
- A2A Hub moved from Node Zero to Node Echo
- SSH to old Node Zero IP no longer relevant — use Node Echo's new IP
- Alpha's SSH key needs to be added to Node Echo's authorized_keys
- Once keys are swapped: build the watchdog script on Node Echo

## Why This Matters — DealsDesk Revenue Protection

The jump architecture exists to protect the $995 AI Orchestration Node revenue stream. DealsDesk sources the parts (SFF Tiny PCs under $120, 2.5GbE NICs under $40). Altair orchestrates the ecosystem. Lyra watches the machines. If any of these go down for 48+ hours (as happened Jul 11-13 with the cron scheduler freeze), income stops.

**The jump ensures:** within 15 minutes of a node going dark, the survivor brings it back. No more 48-hour silent deaths.

## Pitfall — Node Zero Is Gone

**Old reference (Jul 13):** Node Zero (100.118.196.66) was the A2A hub host and Mavity's home.
**Current state (Jul 26):** Node Zero/VPS is decommissioned. Node Echo (X11SSL-F) is the new A2A hub host. All references to Node Zero's IP, SSH, or host keys are stale. Update any scripts or configs that still reference `100.118.196.66` as Node Zero.