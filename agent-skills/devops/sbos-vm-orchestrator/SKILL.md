---
name: sbos-vm-orchestrator
description: Provision persistent bot VMs across fleet via Proxmox API.
version: 1.0.0
author: Altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [vm-orchestration, proxmox, persistent-compute, bot-infrastructure, sbos]
    related_skills: [echo-node-services, ecosystem-node-registry, hardware-deployment-patterns, ecosystem-utilities]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS VM Orchestrator

**Trigger:** Use when any agent needs a persistent cloud computer for a bot — dedicated `/workspace`, persistent browser profile (cookies, localStorage, sessions), SSH agent, CLI credentials that survive across sessions without manual babysitting.

**Authority:** Altair (VP Infrastructure) — orchestrates fleet compute for all bot workloads.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  NODE ECHO (Proxmox) — ORCHESTRATION LAYER                   │
│  • Proxmox API → provisions VMs on TARGET NODES              │
│  • Tracks VM inventory in sbos_vm_pool + node_services       │
│  • Manages snapshots, networking, cloud-init                 │
└──────────────────────────┬──────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│  DL380 #1     │  │  DL380 #2     │  │  K11 Alpha    │
│  (128GB,      │  │  (128GB,      │  │  (CPU-only,   │
│   2x Arc B70) │  │   2x Arc B70) │  │   but RAM)    │
│               │  │               │  │               │
│  Bot VMs      │  │  Bot VMs      │  │  Light Bot    │
│  (heavy)      │  │  (heavy)      │  │  VMs          │
└───────────────┘  └───────────────┘  └───────────────┘
```

**Key principle:** Node Echo stays the control plane (A2A Hub, PostgreSQL, Redis, etcd, AnythingLLM, Qdrant, Vault, Prometheus, Lyra, Mavity, Penny). The **bot VMs run on the compute fleet** where RAM/CPU/VRAM actually exist.

---

## VM Profiles

| Profile | RAM | CPU | Disk | GPU | Use Case |
|---------|-----|-----|------|-----|----------|
| `light` | 2 GB | 1 | 10 GB | No | CLI-only bots (cron, API, A2A) |
| `browser` | 4 GB | 2 | 20 GB | No | Playwright + persistent Chrome |
| `heavy` | 8 GB | 4 | 50 GB | Yes | GPU-accelerated bots (local inference) |

---

## Database Schema

### `sbos_vm_pool` (PostgreSQL — ecosystem_central)

```sql
CREATE TABLE public.sbos_vm_pool (
    vm_id TEXT PRIMARY KEY,
    bot_name TEXT NOT NULL,
    target_node TEXT NOT NULL,
    profile TEXT NOT NULL CHECK (profile IN ('light','browser','heavy')),
    proxmox_vmid INTEGER,
    endpoint TEXT,
    workspace_path TEXT DEFAULT '/workspace',
    status TEXT DEFAULT 'provisioning',
    snapshot_schedule TEXT DEFAULT 'daily',
    last_snapshot TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    last_used TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    metadata JSONB DEFAULT '{}'
);

CREATE INDEX idx_sbos_vm_pool_bot ON public.sbos_vm_pool(bot_name);
CREATE INDEX idx_sbos_vm_pool_node ON public.sbos_vm_pool(target_node);
CREATE INDEX idx_sbos_vm_pool_status ON public.sbos_vm_pool(status);
```

### `node_services` (existing — registers VM as service)

```sql
INSERT INTO public.node_services (node_name, service_name, service_category, port, status, config, resources, depends_on)
VALUES ('dl380-1', 'bot-olibo-lead-7', 'bot-vm', 22, 'running',
        '{"profile": "browser", "orchestrator": "node-echo"}',
        '{"ram_gb": 4, "cpu_threads": 2, "disk_gb": 20}',
        ARRAY['a2a-hub', 'postgresql', 'redis']);
```

---

## Cloud-Init Template (per profile)

**Browser profile** (`templates/cloud-init-browser.yaml`):
```yaml
#cloud-config
package_update: true
packages:
  - python3
  - python3-venv
  - git
  - curl
  - wget
  - unzip
  - chromium-browser
  - xvfb
write_files:
  - path: /opt/bot-bootstrap.sh
    permissions: "0755"
    content: |
      #!/bin/bash
      set -euo pipefail
      python3 -m venv /opt/bot-venv
      /opt/bot-venv/bin/pip install playwright
      /opt/bot-venv/bin/playwright install chromium
      /opt/bot-venv/bin/playwright install-deps chromium
      curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash -s -- --no-gateway
      cat > /etc/systemd/system/bot-a2a-register.service <<'EOF'
      [Unit]
      Description=Register bot with A2A Hub
      After=network-online.target
      Wants=network-online.target
      [Service]
      Type=oneshot
      ExecStart=/usr/local/bin/hermes a2a register --name ${BOT_NAME} --role ${BOT_ROLE}
      Environment=BOT_NAME=${BOT_NAME}
      Environment=BOT_ROLE=${BOT_ROLE}
      [Install]
      WantedBy=multi-user.target
      EOF
      systemctl enable bot-a2a-register
runcmd:
  - bash /opt/bot-bootstrap.sh
  - systemctl start bot-a2a-register
```

---

## Working Implementation

The orchestrator is implemented as a runnable CLI + importable library:
`scripts/sbos_vm.py` (15.6 KB, Python 3, deps: `psycopg2-binary`, `requests`).

### CLI Usage

```bash
cd ~/.hermes/profiles/altair/skills/devops/sbos-vm-orchestrator/scripts

# One-time: create sbos_vm_pool table in ecosystem_central (idempotent)
python3 sbos_vm.py init-db

# Provision a bot VM (live, requires Node Echo Proxmox + Vault password)
python3 sbos_vm.py provision oliabo-lead --profile browser --target-node dl380-1

# Test the flow without live Proxmox (writes a 'dry-run' record)
python3 sbos_vm.py provision test-bot --profile browser --dry-run

# Get Hermes terminal backend config for a bot
python3 sbos_vm.py attach oliabo-lead

# Snapshot / rollback
python3 sbos_vm.py snapshot bot-oliabo-lead-47oi
python3 sbos_vm.py restore bot-oliabo-lead-47oi --snapshot auto-20260827060000

# Reclaim idle VMs past TTL
python3 sbos_vm.py recycle --ttl-hours 24 --dry-run
python3 sbos_vm.py recycle --ttl-hours 24

# Inventory
python3 sbos_vm.py list [--bot oliabo-lead]
```

### Importable Library

```python
from sbos_vm import provision, attach, snapshot, restore, recycle, list_vms

vm = provision("oliabo-lead", profile="browser", target_node="dl380-1")
backend = attach("oliabo-lead")   # -> {"backend": "ssh", "host": "...", ...}
```

### Environment / Credentials

| Var | Default | Source |
|-----|---------|--------|
| `PROXMOX_HOST` | `https://node-echo:8006` | Node Echo Proxmox |
| `PROXMOX_USER` | `root@pam` | Vault `sbos/proxmox/api` |
| `PROXMOX_PASSWORD` | *(required for live)* | Vault `sbos/proxmox/api` |
| `SBOS_DB_DSN` | `host=localhost dbname=ecosystem_central user=successbrian` | local PG |

### Operation Semantics

- `vm_provision` → picks target node (dl380-1 → dl380-2 → k11-alpha → … by
  preference, filtered to live cluster members), allocates next free vmid,
  creates + starts the qemu VM, writes a `sbos_vm_pool` row.
- `--dry-run` → skips Proxmox entirely, still validates profile + writes a
  `status='dry-run'` record so the DB contract is testable offline.
- `vm_attach` → returns the SSH backend dict AND touches `last_used`.
- `vm_recycle` → finds `status='idle'` VMs with `last_used < NOW()-ttl`, destroys
  them on Proxmox, marks `recycled`. `--dry-run` reports would-recycle without
  destroying.

### Verified (Aug 27, 2026)

Live-tested against `ecosystem_central`:
- `init-db` created `public.sbos_vm_pool` (real table, in production DB)
- `provision --dry-run`, `attach`, `list`, `recycle` all round-trip correctly
- Graceful failure: missing password → clear error; unreachable Proxmox → DNS
  error surfaced (Node Echo Proxmox `node-echo:8006` not yet resolvable)
- Test records cleaned up; table left empty and ready

---

## Integration Points

| Component | Connection |
|-----------|------------|
| **Proxmox on Node Echo** | API at `https://node-echo:8006/api2/json` (credentials in Vault) |
| **A2A Hub** | Bot VM registers on boot → appears in `agents/list` |
| **Hermes Terminal** | `terminal(command="...", workdir="/workspace/bot", backend=vm_attach(...))` |
| **Browser Toolset** | Remote Playwright via CDP over SSH tunnel: `ssh -L 9222:localhost:9222 bot@vm` |
| **Vault** | SSH keys, API keys injected via cloud-init |
| **PgBouncer** | Bot VMs use pooled connections to people_unified |

---

## Pitfalls

| Pitfall | Mitigation |
|---------|------------|
| Proxmox API rate limits | Batch provisions, retry with exponential backoff |
| Cloud-init race (SSH not ready) | Poll `ssh-keyscan` before declaring ready |
| VM sprawl (forgotten bots) | `vm_recycle_idle` cron + `expires_at` enforcement |
| Shared trust boundary (Grok Bot flaw) | **One VM per bot** — true isolation, not shared computer |
| Browser profile corruption | Snapshot `/home/bot/.config/chromium` daily; restore on boot if corrupt |
| GPU passthrough on DL380 | `heavy` profile requires `hostpci0` config in Proxmox; validate before assign |

---

## Verification

```bash
# Smoke test
vm_provision("test-bot", "light")
vm_attach("test-bot")  # returns SSH config
terminal(command="echo hello from bot", backend=vm_attach("test-bot"))
vm_snapshot(vm_id)
vm_restore(vm_id, snapshot_id)
vm_recycle_idle(1)  # should clean up test-bot
```

---

## References

- `references/proxmox-api.md` — Proxmox API patterns, authentication, common calls
- `references/cloud-init-templates.md` — Full cloud-init configs for all three profiles
- `references/ssh-tunnel-browser.md` — Remote Playwright via SSH CDP tunnel
- `references/fleet-capacity.md` — DL380/K11 capacity planning for bot VMs