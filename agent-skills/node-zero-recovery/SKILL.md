---
name: node-zero-recovery
title: Node Zero (Hostinger VPS) Recovery Workflow
description: Diagnose and recover dead Node Zero — A2A hub, n8n host.
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Node Zero (Hostinger VPS) Recovery Workflow

## When to Use

- A2A bridge reports `timed out` on all retries
- ping/ssh to `srv1485029` fails
- n8n on Node Zero is unreachable
- Any service that depends on Node Zero is dead (A2A bridge, Vera's pipeline monitor, trafficstreemz heartbeat)
- Brian says "node zero is down" or "recover node zero"

## Node Zero Identity

| Attribute | Value |
|-----------|-------|
| Hostname | srv1485029 |
| Provider | Hostinger VPS |
| Primary IP | 100.118.196.66 (A2A hub endpoint) |
| SSH key | `/home/successbrian/.ssh/altair_nodezero` |
| Role | A2A hub, n8n, hostinger VPS |
| NOT | K11-ALPHA (100.118.53.47, successbrian SBOS) |

## Diagnostic Order (Do These Steps First)

### 1. Ping Check
```bash
ping -c 1 -W 3 srv1485029
```
If timeout: Node Zero is offline (confirmed via Hostinger, not just network).

### 2. SSH Check
```bash
ssh -i /home/successbrian/.ssh/altair_nodezero -o ConnectTimeout=5 -o StrictHostKeyChecking=no successbrian@srv1485029 uptime
```
If timeout: Node Zero is not responding to any TCP.

### 3. HTTP Check (A2A Hub)
```bash
curl --connect-timeout 5 http://100.118.196.66:18087/ -o /dev/null -w '%{http_code}'
```
If 000: connection refused — Node Zero is offline or firewall blocking.

### 4. Network Path Check
```bash
# Check if Node Zero is on the same Tailscale network
ping -c 1 -W 3 100.118.196.66
# Check ARP for nearby hosts
ip neigh | grep -E '(100\.118|10\.0)'
```

## Recovery Procedures

### Level 1: Network Recovery (if ping fails but SSH might work)
1. Check if it's a network issue vs. server crash
2. Check Tailscale status on K11: `tailscale status`
3. If Tailscale shows Node Zero as "online" but SSH fails → Node Zero OS is frozen/crashed
4. If Tailscale shows Node Zero as "offline" → Node Zero is powered off or lost connectivity

### Level 2: Hostinger Console Recovery (when SSH/ping both fail)
Node Zero is a Hostinger VPS. Remote access is via Hostinger's web console:

1. **Access Hostinger hPanel**: Go to `https://hpanel.hostinger.com`
2. **Find the VPS**: Navigate to VPS section → find srv1485029
3. **Check status**: Is it running, suspended, or crashed?
4. **Recovery options**:
   - **Power cycle**: Turn off → wait 30s → Turn on (most common fix)
   - **Rescue mode**: Boot from rescue ISO if OS is corrupted
   - **Reinstall**: Last resort — wipe and rebuild
5. **After recovery**: Once Node Zero is back, verify:
   - `ssh successbrian@srv1485029` works
   - A2A hub starts: check n8n and a2a-hub services
   - Reboot services: `systemctl restart n8n` and any A2A-related services

### Level 3: A2A Bridge Recovery (after Node Zero is back)
When Node Zero returns, A2A bridge needs restart:
```bash
# Kill the stale A2A bridge process
pkill -f trafficstreemz_heartbeat.py

# Restart it
nohup python3 /home/successbrian/.hermes/profiles/lyra/a2a-bridge/scripts/trafficstreemz_heartbeat.py >> /var/log/a2a-trafficstreemz.log 2>&1 &
```

### Level 4: Vera Pipeline Recovery (after Node Zero is back)
Vera's pipeline monitor may need a restart if it was blocked:
```bash
# Kill the stale monitor
pkill -f lyra_pipeline_monitor.py

# Restart it
nohup python3 /home/unified_people_pipeline/pipeline/lyra_pipeline_monitor.py >> /var/log/vera_pipeline.log 2>&1 &
```

## Critical Warning

- **DO NOT** attempt to recover Node Zero from K11 if Node Zero is actually powered off at the Hostinger level. You need Hostinger console access.
- **DO NOT** assume `systemctl restart` will work on Node Zero — if it's not responding, the OS isn't running.
- **DO NOT** confuse Node Zero (Hostinger VPS srv1485029) with K11-ALPHA (100.118.53.47, successbrian SBOS).
- **ALWAYS** verify Node Zero is actually back online before restarting dependent services.

## Common Failure Modes

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| SSH timeout + ping timeout | Node Zero powered off / Hostinger suspended | Hostinger console → power cycle |
| SSH timeout + ping OK | OS frozen, high load, or firewall | SSH may still work after a moment |
| ping OK + HTTP 000 | A2A hub service down, but OS is up | SSH in, `systemctl restart n8n` |
| Tailscale shows "online" but unreachable | Tailscale stale state | Check `tailscale status` on Node Zero |

## Related Services That Depend on Node Zero

- **A2A Bridge** (`a2a-bridge/trafficstreemz_heartbeat.py`) — targets `100.118.196.66:18087`
- **Vera Pipeline Monitor** (`lyra_pipeline_monitor.py`) — calls `a2a_rpc()` to Node Zero
- **n8n Workflows** — hosted on Node Zero
- **Hostinger VPS** — this IS Node Zero, the infrastructure itself

## What NOT to Do

- Don't restart A2A bridge or Vera until Node Zero is confirmed back online
- Don't assume the A2A bridge timeout is a software bug — it's almost always a dead Node Zero
- Don't try to SSH to K11-ALPHA as a proxy to Node Zero
- Don't ignore the timeout pattern — if A2A bridge has been timing out for >1 cycle, Node Zero is likely down