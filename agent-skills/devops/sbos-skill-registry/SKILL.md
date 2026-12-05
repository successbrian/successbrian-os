---
name: sbos-skill-registry
description: Private skill catalog for SBOS fleet agents on Node Echo.
version: 1.0.0
author: Altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [skill-registry, private-catalog, fastapi, node-echo]
    related_skills: [sbos-vm-orchestrator, echo-node-services, hermes-agent, ecosystem-utilities]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Skill Registry

**Trigger:** Use when deploying or managing the internal skill registry service on Node Echo — a private FastAPI catalog that replaces the public Nous hub for SBOS agents.

**Authority:** Altair (VP Infrastructure) — runs on Node Echo LXC.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  NODE ECHO LXC: skill-registry (512MB RAM, 1 vCPU)           │
│  Port: 8080 (internal, Tailscale: skill-registry.node-echo) │
│  Backend: SQLite + file storage                              │
└──────────────────────────┬──────────────────────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│  Hermes CLI   │  │  Bot VM       │  │  Cron Sync    │
│  `hermes skills│  │  cloud-init   │  │  (daily)      │
│   search/install`│  │  pulls skills │  │  mirrors hub  │
└───────────────┘  └───────────────┘  └───────────────┘
```

---

## API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/api/skills` | List all skills (name, description, version, category, tags) |
| `GET` | `/api/skills/<name>` | Full SKILL.md + linked files |
| `POST` | `/api/skills` | Publish new skill (Altair/Meghan only) |
| `PATCH` | `/api/skills/<name>` | Update skill |
| `GET` | `/api/skills/<name>/files/<path>` | Raw file (script, template, reference) |
| `GET` | `/api/search?q=<query>` | Full-text search across all skills |

---

## Database Schema (SQLite)

```sql
-- /var/lib/skill-registry/skills.db
CREATE TABLE skills (
    name TEXT PRIMARY KEY,
    version TEXT,
    description TEXT,
    category TEXT,
    tags TEXT,
    author TEXT,
    license TEXT,
    homepage TEXT,
    related_skills TEXT,
    skill_md TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    published_by TEXT
);

CREATE TABLE skill_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_name TEXT REFERENCES skills(name),
    path TEXT,
    content TEXT,
    is_binary INTEGER DEFAULT 0,
    UNIQUE (skill_name, path)
);

CREATE INDEX idx_skills_category ON skills(category);
```

---

## Agent Boot Flow (Cloud-Init)

```yaml
# cloud-init snippet for bot VMs (added to sbos-vm-orchestrator templates)
runcmd:
  - SKILL_REGISTRY="http://skill-registry.node-echo.tailnet:8080"
  - for skill in $(curl -s "$SKILL_REGISTRY/api/skills?category=devops" | jq -r '.[].name'); do
      hermes skills install "$SKILL_REGISTRY/api/skills/$skill" --profile altair;
    done
```

---

## Hermes CLI Integration

```yaml
# ~/.hermes/config.yaml
skills:
  sources:
    - name: "sbos-internal"
      url: "http://skill-registry.node-echo.tailnet:8080"
      priority: 10
    - name: "nous-hub"
      url: "https://hermes-agent.nousresearch.com"
      priority: 20
```

Usage:
```bash
hermes skills search "proxmox"
hermes skills install sbos-internal/sbos-vm-orchestrator
hermes skills update --source sbos-internal
```

---

## Daily Sync Cron (on Node Echo)

```bash
#!/bin/bash
# /opt/skill-registry/sync.sh — runs daily via systemd timer

REGISTRY="http://localhost:8080"

# 1. Pull approved public skills from Nous hub (maintain allowlist in DB)
# 2. Push internal skills to registry DB
# 3. Generate index for `hermes skills search` compatibility

curl -X POST "$REGISTRY/api/skills" \
  -H "Content-Type: application/json" \
  -d @/home/successbrian/.hermes/profiles/altair/skills/devops/sbos-vm-orchestrator/SKILL.md
```

---

## Deployment (Node Echo Proxmox LXC)

```bash
# On Node Echo Proxmox
pct create 200 local:vztmpl/ubuntu-24.04-standard_24.04-1_amd64.tar.zst \
  --hostname skill-registry \
  --cores 1 --memory 512 --swap 512 \
  --rootfs local-lvm:4 \
  --net0 name=eth0,bridge=vmbr0,ip=dhcp \
  --features nesting=1 \
  --unprivileged 1

# Inside LXC:
# 1. apt update && apt install -y python3 python3-venv sqlite3 tailscale
# 2. python3 -m venv /opt/skill-registry/venv
# 3. /opt/skill-registry/venv/bin/pip install fastapi uvicorn sqlite-utils
# 4. Deploy FastAPI app (see references/fastapi-app.py)
# 5. systemd unit: /etc/systemd/system/skill-registry.service
# 6. tailscale up --authkey=<from-vault> --hostname=skill-registry
# 7. DNS: skill-registry.node-echo.tailnet → LXC IP
```

---

## References

- `references/fastapi-app.py` — Complete FastAPI application
- `references/systemd-units.md` — Service and timer units
- `references/tailscale-setup.md` — Tailscale configuration
- `references/hermes-cli-config.md` — Hermes skills.sources configuration