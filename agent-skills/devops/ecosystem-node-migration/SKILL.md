---
name: ecosystem-node-migration
description: Use when moving workloads across nodes. Migration planning.
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Node Migration

Class-level skill for planning and executing workload migrations between machines in the SuccessBrian ecosystem. Covers inventorying source nodes, registering destination nodes in DealsDesk's `inv_builds` table, and executing migrations in dependency order.

## CRITICAL NODE ASSIGNMENT RULES (User-Enforced)

**READ THESE BEFORE ANY MIGRATION PLANNING:**

| Node | Role | NEVER Assign |
|------|------|--------------|
| **Aoostar24-680M-A / Aoostar24-680M-B** | AI Inference ONLY (penny 8k/32k) | NO agents, NO gateways, NO cron |
| **K11-Alpha / K11-Bravo** | AI Inference ONLY (Ollama cognitive) | NO agents, NO gateways, NO cron |
| **Precision 3620** | dealsdesk gateway ONLY | Other agents |
| **DL380 Cluster** | Agent Host (control plane + workers + PostgreSQL) | Inference workloads |
| **F2** | Cognitive Inference (Ollama) | Agents |

**VIOLATION = USER FRUSTRATION.** These rules were corrected 5+ times in one session.

## Node Naming Convention (Established Aug 2026)

**Pattern:** `<Platform><RAM_GB>-<GPU>-<Letter>`

| Example | Meaning |
|---------|---------|
| `Aoostar24-680M-A` | Aoostar, 24 GB RAM, Radeon 680M, Node A (primary 8k) |
| `Aoostar24-680M-B` | Aoostar, 24 GB RAM, Radeon 680M, Node B (hybrid 8k/32k) |
| `Aoostar32-780M-A` | Aoostar, 32 GB RAM, Radeon 780M, Node A |
| `DL380-256-P440-A` | DL380, 256 GB RAM, P440 controller, Node A |

**Rules:**
- Platform: `Aoostar`, `DL380`, `DL360`, `Precision`, `K11`, `F2`
- RAM: Total system RAM in GB
- GPU: iGPU model (680M, 780M) or controller (P440, P840) for storage nodes
- Letter: A, B, C... for multiple identical nodes
- **Use in `build_name` column** — enables grep/sort/filter by platform/capability

---

## READ DB FIRST WORKFLOW (Mandatory)

Before ANY node discussion or migration planning:

1. **Query `inv_builds`** — `SELECT * FROM inv_builds WHERE is_active_utility=true;`
2. **Query `assigned_workloads`** — See what's already assigned
3. **Query AnythingLLM** — Check workspace assignments
4. **THEN speak** — Never assume, verify from source

---

## Triggers

- "Move everything off X machine"
- "Migrate X workloads to Y"
- "What needs to move off Alpha / Node-Zero"
- "Plan the node migration"

## Node Registry: inv_builds (ecosystem_central DB)

DealsDesk's `inv_builds` table doubles as the ecosystem node registry. Key columns:

| Column | Type | Purpose |
|--------|------|---------|
| `build_name` | text | Machine identifier (e.g. 'dl380-1', 'k11-alpha') |
| `build_stage` | varchar(30) | Set to 'DEPLOYED' for ecosystem nodes |
| `is_active_utility` | boolean | Set TRUE to mark as ecosystem node |
| `spec_json` | jsonb | Hardware specs: cpu, ram, disk, gpu, form, model |
| `assigned_workloads` | jsonb | Array of {workload, components[], source, note} |
| `status` | text | 'PENDING_INSTALL', 'READY', 'ACTIVE', 'PENDING_DRIVE' |

### Insert Pattern
```sql
INSERT INTO inv_builds (build_name, status, build_stage, is_active_utility, spec_json, assigned_workloads, notes)
VALUES (
  'machine-name',
  'READY',
  'DEPLOYED',
  true,
  '{"cpu":"...", "ram":"...", "disk":"...", "gpu":"...", "form":"...", "model":"..."}',
  '[{"workload":"name","components":["svc1"],"source":"K11-Alpha"}]',
  'Context.'
);
```

## Migration Workflow

### 1. Inventory Source
- List services: `systemctl list-units --type=service --state=running`
- List cron: `crontab -l`
- Check RAM/CPU: `ps aux --sort=-%mem`
- DB sizes: `SELECT datname, pg_size_pretty(pg_database_size(datname)) FROM pg_database`
- Categorize: inference, data, commerce, agents, enrichment, infrastructure

### 2. Register Destinations
- Insert each node into inv_builds with `is_active_utility=true`
- Set status: READY / PENDING_INSTALL / PENDING_DRIVE
- Assign workloads via `assigned_workloads` JSONB

### 3. Verify Access
- Tailscale: `tailscale status`
- SSH user discovery: try `root` first, then `successbrian`, then `altair`
- Check `~/.ssh/` for node-specific keys (e.g. `altair_nodezero`)

### 4. Execute in Order
1. Databases first — pg_dumpall, restore, verify
2. Services next — stop on source, start on dest
3. Cron jobs last — migrate, verify execution
4. Update connection strings

## Workload Categories

| Category | Examples | Fits |
|----------|----------|------|
| Inference | Ollama models | K11, DL380 — heavy CPU/RAM |
| Data | Postgres, AnythingLLM | DL380, server-grade |
| Commerce | DealsDesk, eBay scrapers | Precision, ProDesk |
| Enrichment | Firefox, MSV, ThatsThem | Z240, ProDesk — heavy CPU |
| Agents | Hermes gateways | Z240, ProDesk — light per-agent |
| Infrastructure | A2A hub, monitoring | Any 8GB+ node |
| Waydroid | Android emulation | 4-6GB RAM, dedicated node |

## Pitfalls

### Verify GPU — don't assume
Always check: `lspci | grep -i vga` and `ollama ps`. Ryzen 9 machines have Radeon 780M integrated — no discrete GPU.

### SSH user varies by node
Try `root` → `successbrian` → `altair`. Node-specific keys in `~/.ssh/` may only work for one user.

**Node-Zero (srv1485029):** ONLY root works. `ssh -i ~/.ssh/altair_nodezero root@srv1485029.tail957751.ts.net`. successbrian and altair rejected. Key at `~/.ssh/altair_nodezero` on K11. See `devops/scraper-infrastructure` for full Zero access and cross-node scraper inventory patterns.

### Redis may be redundant
A2A hub handles message queueing natively. If both parties are A2A agents, drop redis-bridge + redis-server. Verify before migrating Redis infrastructure.

### DB size ≠ RAM needed
242GB database on 128GB RAM: `shared_buffers=40GB`, OS caches hot pages. Check `pg_stat_user_tables` for scan patterns, not just `pg_database_size`.

### inv_builds is transitional
Works via `is_active_utility=true` + `assigned_workloads` JSONB but designed for build-to-flip. For 20+ nodes, a dedicated `ecosystem_nodes` table would be cleaner. Use inv_builds until then with `build_stage='DEPLOYED'`.

---

## Connectivity Optimization (Removing Proxy/Tunnel Dependencies)

When workloads are routing through unnecessary SSH tunnels or SOCKS proxies to reach other nodes, reroute them to direct Tailscale connections instead.

### Safe Removal Order
1. **Verify direct connectivity first** — Test the destination port before killing the proxy: `psql "host=<target-ip> port=5432 ..."` or `redis-cli -h <ip> ping`.
2. **Kill the proxy process** — `pkill -f "ssh -D"` or `kill <pid>` from `ss -tlnp | grep <proxy-port>`.
3. **Update application config** — Change env vars, config files, and systemd unit `Environment=` directives from tunnel/proxy endpoints to direct IPs.
4. **Update systemd services** — Not just scripts: `systemctl cat <service>` may have `Environment=REDIS_HOST=100.118.x.x` that overrides script defaults.
5. **Remove SSH tunnel autostart** — Check for systemd services, cron jobs, or scripts that recreate the tunnel.
6. **Verify** — Restart services, confirm they connect directly, confirm port 1080 (or proxy port) is no longer listening.

### Common Patterns
- **Redis**: Often runs locally on Alpha (`127.0.0.1:6379`), but service configs may hardcode Node Zero IP (e.g., `REDIS_HOST=100.118.196.66` in systemd env vars). Check both script defaults AND systemd unit files.
- **PostgreSQL**: Direct Tailscale IP (e.g., `100.118.53.47:5432`) works between Tailscale nodes. No SSH tunnel needed if both nodes are on Tailscale.
- **Scripts with fallback logic**: Some scripts (e.g., email_tracker.py) have `USE_REMOTE = False` that falls back to `tailscale ssh` if direct connection fails. Ensure direct connectivity is reliable before removing the fallback, or hardcode `USE_REMOTE = False` permanently.

### How to Find Hidden Proxy Configs
- `ss -tlnp | grep 1080` — Find active SOCKS proxies.
- `grep -r "100.118.196.66" /etc/systemd/` — Find Node Zero references in systemd units.
- `grep -r "ssh -D\|1080\|SOCKS" /home/*/workspace/ /root/vibecoder/` — Find proxy references in code.
- `systemctl list-unit-files --type=service` — Look for tunnel/dashboard services.
- `crontab -l; ls /etc/cron.d/` — Check for tunnel startup cron jobs.

