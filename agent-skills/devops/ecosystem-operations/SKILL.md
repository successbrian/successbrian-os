---
name: ecosystem-operations
description: Run deep digs, rename agents, fix gateways, link SBOS tasks.
version: 1.0.0
author: altair
license: MIT
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Operations Skill

## When to Use

- Running a deep dig into the ecosystem (verify services, databases, agents, cron)
- Renaming/repurposing Hermes agents (profile, config, systemd, cron, A2A)
- Troubleshooting gateway failures (systemd env vars, messaging platforms, provider fallbacks)
- Creating SBOS tasks linked to altair.issues
- Establishing operational protocols (issues logging, daily huddles)

## Core Patterns

### 1. Deep Dig Protocol (Sep 2026)

Every ecosystem deep dig follows:

```
CONSULT → VERIFY → ACT → LINK → REPORT
```

**Steps:**
1. **Consult second_brain** - `altair.second_brain` for recent facts, `altair.recheck_registry` for due items
2. **Verify infrastructure** - Postgres connectivity, systemd services, A2A hub registration (⚠️ check agent COUNT, not just response — empty `{"agents":{}}` passes error-detection filters, see huddle-scan-session-notes `references/huddle-health-verification.md`), cron jobs
3. **Check ecosystem health** - Load avg, memory, disk, gateway status, revenue pipeline
4. **Act on 80%+ confidence items** - Create SBOS tasks immediately
5. **Research <80% items** - Use system queries, web search to build confidence
6. **Link everything** - altair.issues entries + successbrian_os.tasks with `TASK LINKED TO I-XX:` prefix
7. **Write to second_brain** - Document findings, protocol updates, new issues
8. **Report to Brian** - Tasks created, discrepancies, questions

### 2. Agent Renaming/Repurposing Workflow

**Complete checklist:**

```bash
# 1. Archive old profile
mkdir -p /reports/archive && cp -r ~/.hermes/profiles/old-name/* /reports/archive/
mv ~/.hermes/profiles/old-name ~/.hermes/profiles/new-name

# 2. Rewrite SOUL.md for new mission
# 3. Update config.yaml (model providers, NO kilo-auto/free, NO ollama unless Brian says)
# 4. Clear old cron jobs (jobs.json = [], remove cron artifacts)
# 5. Update systemd service
#    - Stop/disable old service
#    - Rename service file
#    - Update HERMES_HOME, HERMES_PROFILE, Description
#    - Enable/start new service
# 6. Create new cron jobs (heartbeat, daily huddle)
# 7. Archive state.db
# 8. Write second_brain entry
# 9. Verify A2A registration (appears on first heartbeat)
```

**Red lines:**
- NO kilo-auto/free in configs (Brian directive)
- NO ollama in configs (Brian directive)
- Sonic is the default and the base model (DeepSeek cloud removed 2026-12-05); fallbacks MUST be: nemotron-3-ultra:free, nemotron-3-super:free, stepfun/step-3.7-flash:free, inclusionai/ling-3.0-flash-vl:free
- No Telegram unless explicitly needed
- Quality gate: email+phone+address completeness >80% before marking complete

### 3. Gateway Troubleshooting Patterns

**Common failure modes:**

| Symptom | Root Cause | Fix |
|---------|------------|-----|
| Service FAILED, exit code 1 | Missing key/config in systemd Environment | Add the required `Environment=` entries to the service file (note: DEEPSEEK_API_KEY is retired — DeepSeek cloud removed 2026-12-05) |
| Service FAILED, restart counter high | No messaging platforms configured | Add Telegram/Discord config OR accept cron-only mode |
| SIGKILL at high load | System load spike (39+ concurrent psql) | PgBouncer pooling, query queue management |
| Active but no A2A registration | Gateway hasn't sent heartbeat yet | Wait for heartbeat interval, verify with `agents/list` |
| Service inactive (dead), unit valid/enabled | Process exited cleanly (SIGTERM under load, manual stop) | `systemctl start <service>` — fastest recovery, no config change needed |

**Systemd env check:**
```bash
cat /proc/<PID>/environ | tr '\0' '\n' | grep HERMES
# Must show correct HERMES_HOME and HERMES_PROFILE
```

### 3b. Node Zero / Remote Node Recovery Pattern

When a Hermes agent on a remote node (e.g., Node Zero / srv1485029) shows `inactive (dead)`:

```bash
# 1. Check service status
ssh <node> systemctl status <service>.service

# 2. If unit is valid/enabled but inactive — start it
ssh <node> systemctl start <service>.service
# Comes up in ~14ms if config valid

# 3. Check dependent services that may also be disabled
# Common pattern: main service dead → dependent bridges/watchers also disabled
for svc in <service>-alpha-bridge searxng watchdog-<node>; do
  ssh <node> "systemctl enable $svc.service && systemctl start $svc.service"
done

# 4. Verify A2A hub registration (wait for heartbeat)
curl -s -X POST "http://<A2A_HOST>:18087/" -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}' | python3 -c "..."
```

**Key lesson**: Don't assume crash when `inactive (dead)` — the process may have exited cleanly. `systemctl start` is the correct first action. Enable dependent services that were disabled as collateral.

### Ecosystem Analysis Engine (Altair Daily Decision Support)

`/home/successbrien/scripts/ecosystem_analysis.py` — Altair's daily decision-support script. Run at start of each active session. Produces structured JSON covering ecosystem needs (NOT revenue — revenue tracking is handled by other agents).

**CRITICAL: User correction — Node Echo is NOT more important than alpha-01.** Alpha-01 (k11-alpha) is the primary node, currently overloaded, running most processes. Node Echo is BUILD_IN_PROGRESS with 16 planned services, 0 build_instances, 0 build_systems entries. DO NOT assume Node Echo is the most important node — alpha-01 is, per the data and per the user.

**CRITICAL: Node importance comes from the data, not assumptions.** Before writing that a node is "primary" or "most important," verify with ALL available data sources:
1. `node_performance` table: status, current_load, max_concurrent
2. `grading_nodes` table: capabilities, status, last_heartbeat
3. `inv_builds` table: is_active_utility, assigned_workloads, daily_utility_value, EVACUATED notes
4. `fleet_dashboard` table: build_stage, phase_name, next_unlock
5. `tailscale status`: actual online/offline status

**Never assume importance from a single data source.** Alpha-01 has 0 services in node_services (data gap) but IS active per node_performance, grading_nodes (capabilities set), inv_builds (is_active_utility=true, EVACUATED→pure inference, workloads=109 chars), and fleet_dashboard (DEPLOYED). Node Echo has 16 planned services in node_services but 0 build_instances and 0 build_systems. More services in node_services does NOT mean more important.

**Scope** (what it covers — ecosystem needs only):
- **Node Inventory**: Auto-discovers nodes from tailscale peer list (filters to infrastructure peers only). Tracks online/offline status, IP, services running. alpha-01=primary/overloaded, node-zero=phase-out, gamma-01=offline.
- **Asset Status**: Deployed, parts received, procurement, planned hardware.
- **Deployment Analysis**: Owned+deployed+utilization, owned+deployable+not-deployed, owned+not-deployable.
- **Inference**: llama-server/Ollama model status (alpha: Sonic/Penny/Morpheus), Colibri tier inventory (non-alpha hosts), deployment status.
- **Decisions**: DECISIONS_NEEDED list

**NOT in scope** (other agents/systems handle these):
- **Revenue tracking** — DealsDesk domain. `ecosystem_central` has no `ecosystem.revenue`; revenue data is in `public.revenue_events` and `public.revenue_velocity` (both 0 rows — pipeline dead, system state not bug)
- **Huddle task management** — separate system. Script does NOT query `huddle_tasks` or `huddle_followups` and does NOT reference "huddle" in any output field. Per Brian: "this system is NOT worried about huddle tasks"
- **Content pipeline backlog** — Content agent domain

**Data sources**: `public.build_systems`, `public.x79_cluster_build_plan`, `public.rack_capacity_view`, `dealsdesk.content_pipeline`, `altair.second_brain`, `ollama list/ps` (NO huddle_tasks, NO huddle_followups — huddle management is separate system per Brian directive)

**Verification**: Ad-hoc via `tempfile.NamedTemporaryFile(prefix='hermes-verify-')` — 31/31 ALL PASS (verified Sep 19). Pattern: write verify script to tempfile, run via subprocess, `os.unlink()` cleanup. No test framework. Temp files confirmed deleted via `ls`.

**Ecosystem Analysis Engine v7d (Sep 19)** — now includes tailscale auto-discovery:
- Runs `tailscale status`, discovers infrastructure peers (filters out Brian's laptops/phones via INFRA_PATTERN: k11, srv, alpha, gamma, deal, node-echo, dl380, etc.)
- Maps tailscale peers to node IDs via `TAILSCALE_NODE_MAP`: k11-alpha=alpha-01, srv1485029=node-zero
- Unmapped peers show tailscale_status=active until mapped to a node_id
- Node inventory: alpha-01=active (primary, overloaded), node-zero=active (phase-out), gamma-01=offline (not connected via tailscale, 77+ days offline)
- Also produces asset_status, deployment analysis, DECISIONS_NEEDED
- Script: `/home/successbrien/scripts/ecosystem_analysis.py` (v7d, ~326 lines)
- Node Echo planning note: `/home/successbrien/scripts/node-echo-build-desk-planning`

**CRITICAL tailscale parsing lesson**: tailscale peer "idle" does NOT mean offline — it means reachable but idle. Only peers with "offline" keyword are truly offline. k11-alpha shows "idle" but IS alpha-01 (primary, active — most processes running there).

**node_services table** (`ecosystem_central.public`): 34 services across 4 nodes — DL380-Gen8-1 (5), DL380-Gen8-2 (5), Node Echo (16: A2A Hub, AnythingLLM, etcd, Grafana, Vault, Loki+Promtail, Lyra, PgBouncer, Pi-hole, PostgreSQL, Prometheus, Qdrant, Redis, SBOS, step-ca, Tailscale Subnet Router), Precision 3620 (8). Columns: id, node_name, service_name, service_category, port, status, config (jsonb), resources (jsonb), depends_on (text[]), created_at, updated_at. Services don't link to build_instances via canonical node name — gap remains.

**Ecosystem Analysis Engine (Altair Daily Decision Support)**

`/home/successbrien/scripts/ecosystem_analysis.py` — Altair's daily decision-support script. Run at start of each active session. Produces structured JSON covering ecosystem needs (NOT revenue — revenue tracking is handled by other agents). v7d includes tailscale auto-discovery.

**CRITICAL: User correction — Node Echo is NOT more important than alpha-01.** Alpha-01 (k11-alpha) is the primary node, currently overloaded, running most processes. Node Echo is BUILD_IN_PROGRESS with 16 planned services, 0 build_instances, 0 build_systems entries. DO NOT assume Node Echo is more important than alpha-01 — alpha-01 is, per the data and per the user.

**CRITICAL: Node importance comes from the data, not assumptions.** Before writing that a node is "primary" or "most important," verify with ALL available data sources:
1. `node_performance` table: status, current_load, max_concurrent
2. `grading_nodes` table: capabilities, status, last_heartbeat
3. `inv_builds` table: is_active_utility, assigned_workloads, daily_utility_value, EVACUATED notes
4. `fleet_dashboard` table: build_stage, phase_name, next_unlock
5. `tailscale status`: actual online/offline status

**Never assume importance from a single data source.** Alpha-01 has 0 services in node_services (data gap) but IS active per node_performance, grading_nodes (capabilities set), inv_builds (is_active_utility=true, EVACUATED→pure inference, workloads=109 chars), and fleet_dashboard (DEPLOYED). Node Echo has 16 planned services in node_services but 0 build_instances and 0 build_systems. More services in node_services does NOT mean more important.

**Scope** (what it covers — ecosystem needs only):
- **Node Inventory**: Auto-discovers nodes from tailscale peer list (filters to infrastructure peers only). Tracks online/offline status, IP, services running. alpha-01=primary/overloaded, node-zero=phase-out, gamma-01=offline.
- **Asset Status**: Deployed, parts received, procurement, planned hardware.
- **Deployment Analysis**: Owned+deployed+utilization, owned+deployable+not-deployed, owned+not-deployable.
- **Inference**: llama-server/Ollama model status (alpha: Sonic/Penny/Morpheus), Colibri tier inventory (non-alpha hosts), deployment status.
- **Decisions**: DECISIONS_NEEDED list

**Colibri model tiers**:
- Tier 1: AOOSTAR Colibri host (CPU-only, Qwen2.5 7B / MiniCPM5 2B)
- Tier 2: 4x X79 nodes (Qwen3.6 35B — needs assembly, ~$431 first board)
- Tier 3: DL380 512GB/1TB (DeepSeek V4 284B, GLM-5.2 744B)
- Tier 3.5: 3-Node EPYC RPC cluster

**NO OLMoE 7B** — Colibri runs bigger smarter models. All OLMoE references removed from second_brain and KB. Verified: 0 OLMoE matches in both databases.

**Run it**: `python3 /home/successbrien/scripts/ecosystem_analysis.py` — compiles, runs, JSON output, writes KB snapshot, <1 second.

**Scope**: Ecosystem needs only — inference, hardware, infrastructure, decisions. NOT revenue (DealsDesk), NOT huddle tasks (separate system). NO OLMoE 7B.

**Ecosystem Analysis Engine (Altair Daily Decision Support)**

`/home/successbrien/scripts/ecosystem_analysis.py` — Altair's daily decision-support script. Run at start of each active session. Produces structured JSON covering ecosystem needs (NOT revenue — revenue tracking is handled by other agents). v7d includes tailscale auto-discovery.

**Scope** (what it covers — ecosystem needs only):
- **Node Inventory**: Auto-discovers nodes from tailscale peer list (filters to infrastructure peers only). Tracks online/offline status, IP, services running. alpha-01=primary/overloaded, node-zero=phase-out, gamma-01=offline.
- **Asset Status**: Deployed, parts received, procurement, planned hardware.
- **Deployment Analysis**: Owned+deployed+utilization, owned+deployable+not-deployed, owned+not-deployable.
- **Inference**: llama-server/Ollama model status (alpha: Sonic/Penny/Morpheus), Colibri tier inventory (non-alpha hosts), deployment status.
- **Decisions**: DECISIONS_NEEDED list.

**NOT in scope**: Revenue tracking, huddle tasks (separate system per Brian).

**Data sources**: `public.node_performance`, `public.node_services`, `public.build_instances`, `public.build_systems`, `public.owned_hardware`, `altair.fleet_dashboard`, `tailscale status`, `ollama list/ps`. NO huddle_tasks, NO huddle_followups.

**Verification**: Ad-hoc via `tempfile.NamedTemporaryFile(prefix='hermes-verify-')` — 31/31 ALL PASS (verified Sep 19). Pattern: write verify script to tempfile, run via subprocess, `os.unlink()` cleanup. No test framework. Temp files confirmed deleted via `ls`.

**Colibri model tiers**:

**Colibri model tiers**:
- Tier 1: AOOSTAR Colibri host (CPU-only, Qwen2.5 7B / MiniCPM5 2B)
- Tier 2: 4x X79 nodes (Qwen3.6 35B — needs assembly, ~$431 first board)
- Tier 3: DL380 512GB/1TB (DeepSeek V4 284B, GLM-5.2 744B)
- Tier 3.5: 3-Node EPYC RPC cluster

**NO OLMoE 7B** — Colibri runs bigger smarter models. All OLMoE references removed from second_brain and KB. Verified: 0 OLMoE matches in both databases.

**Run it**: `python3 /home/successbrian/scripts/ecosystem_analysis.py` — compiles, runs, JSON output, writes KB snapshot, <1 second.

**Scope**: Ecosystem needs only — inference, hardware, infrastructure, decisions. NOT revenue (DealsDesk), NOT huddle tasks (separate system). NO OLMoE 7B. See `references/ecosystem-analysis-engine.md` for session detail and node status.

### Pipeline Health Check Protocol (Cron Job Pattern)

Run when assessing ecosystem pipeline health. The canonical sequence:

```
1. velocity_aggregator.py --daily        → revenue stream metrics
2. Query DB tables across TWO databases  → ecosystem_central (data) + altair (personal)
3. Check process status (ps aux)         → enrichment workers, scrapers
4. Check A2A inbox (~/.a2a-alert)        → Mavity Watchdog alerts
5. Log to monitoring_system_health       → ecosystem_central.public
6. Escalate via A2A + knowledge_bridge   → meghan-alpha
7. Write agent_dreams                    → altair.public
```

**Key table locations (NEVER assume — verify with information_schema first):**

| Table | Database | Key columns |
|-------|----------|-------------|
| `monitoring_system_health` | ecosystem_central | system_name, check_name, status, value, threshold, message, checked_at |
| `production_hourly` | ecosystem_central | pipeline_name, hour_bucket, metric_name, metric_value, alert_triggered, recorded_at |
| `pipeline_throughput` | ecosystem_central | snapshot_at, pipeline_name, pending_count, in_progress_count, completed_today, cf_blocks_today |
| `pipeline_health` | ecosystem_central | check_time, period, total_new_names, sources_active, sources_error, alert_triggered, alert_reason |
| `velocity_events` | ecosystem_central | created_at |
| `velocity_metrics` | ecosystem_central | week_start, stream, deals_entered, deals_qualified, deals_flipped, total_profit_usd |
| `revenue_events` | ecosystem_central | created_at (revenue tracking — NOT in ecosystem.revenue schema) |
| `revenue_velocity` | ecosystem_central | week_start, stream, revenue (revenue tracking — system state as of Sep 19: 0 rows) |
| `knowledge_bridge` | altair | target, source, message, created_at |
| `agent_dreams` | altair | agent, category, title, content, created_at |

**⚠️ IMPORTANT — Revenue schema reality**: `ecosystem_central` does NOT have an `ecosystem.revenue` schema/table. Revenue data lives in `public.revenue_events` and `public.revenue_velocity`. Both are 0 rows as of Sep 19, 2026 — the revenue pipeline is DEAD, not returning empty data. This is a system state, not a bug. Revenue tracking is DealsDesk's domain; ecosystem analysis (e.g., `ecosystem_analysis.py`) deliberately excludes revenue per Brian's directive.

**Always check column names before querying** — LLMs guess wrong ~80% of the time:
```sql
SELECT column_name FROM information_schema.columns WHERE table_name='X' ORDER BY ordinal_position;
```

**Cross-DB routing is critical**: ecosystem_central holds pipeline/monitoring data; altair holds personal records. Use `psql -d ecosystem_central` then unqualified table names. NEVER do `ecosystem_central.public.tablename` (cross-DB reference error).

**Staleness thresholds**:
- monitoring_system_health: >30min = stale
- production_hourly: >2h = stale
- velocity_events: >30 days = CRITICAL
- pipeline_health cron: >1 day = stalled

**Process verification**: Always `ps aux | grep` for process names AND check systemd separately — services can be ACTIVE while underlying PIDs are zombie/orphaned (common with thatsthem-scraper and vera_enricher).

**Full session reference**: See `references/pipeline-health-check-sep2026.md` for a complete health check run with all findings.

### 3d. YouTube Enrichment Pipeline Backlog Monitoring

The `youtube-pipeline.service` on Node Zero runs continuous parallel discovery+enrichment. Key metrics to monitor:

```bash
# Check service status
systemctl status youtube-pipeline.service

# Key log pattern — backlog throttling discovery:
# [round N] backlog 10000 > 3000, skipping discovery (enriched=16273)

# Query DB for enrichment progress:
sudo -u postgres psql -d people_unified -c "
  SELECT COUNT(*) FROM people.yt_channels;
  SELECT COUNT(*) FROM people.yt_videos;
  SELECT COUNT(*) FROM people.yt_channels WHERE emails IS NOT NULL AND array_length(emails, 1) > 0;
"

# Config knobs (in /root/youtube_pipeline.py):
# ENRICH_WORKERS = 40        # Reduce if memory/CPU contention (Node Zero: 4 cores/15GB)
# MAX_QUEUE_BACKLOG = 3000   # Increase to allow discovery while draining
# DISCOVERY_SLEEP = 60       # Seconds between discovery rounds
```

**When to act**: If backlog > MAX_QUEUE_BACKLOG for extended period → discovery paused. Options:
1. Increase `MAX_QUEUE_BACKLOG` (e.g., 20000) to allow continued discovery
2. Reduce `ENRICH_WORKERS` to 15-20 to lower resource contention
3. Let it drain (hours at current rate)

### 4. DeepSeek Balance: RETIRED (lane removed 2026-12-05)

**Explicit rule (Brian directive Sep 12 2026, retired by his 2026-12-05 ruling):**

The DeepSeek cloud lane no longer exists — there is no balance to check or log. Sonic is the base model.

**Fallback chain (always available, NO kilo-auto/free, NO ollama):**
1. `nvidia/nemotron-3-ultra-550b-a55b:free` (primary via kilocode)
2. `nvidia/nemotron-3-super-120b-a12b:free`
3. `stepfun/step-3.7-flash:free`
4. `inclusionai/ling-3.0-flash-vl:free`

All agents override to these at runtime. Standard ops pattern.

### 5. Issues Table Protocol (Sep 12 2026)

**Every deep dig creates entries in `altair.issues`:**

```sql
INSERT INTO altair.issues (issue_id, title, description, priority, tier_label, 
  source_huddle, revenue_impact, status, owner, brian_decision_needed)
VALUES ('I-XX', 'Title', 'Description', 'T1-T4', 'domain', 
  'source-huddle', 'impact', 'open', 'owner', true/false);
```

**Then create linked SBOS task:**
```sql
INSERT INTO successbrian_os.tasks (title, description, ..., assigned_to)
VALUES ('TASK LINKED TO I-XX: [action]', 'Linked to altair.issues I-XX...', ...);
```

**Write to second_brain:**
```sql
INSERT INTO altair.second_brain (topic, category, content, confidence, ...)
VALUES ('Issue I-XX discovered', 'domain', '...', 'high', ...);
```

⚠️ **Column names**: `topic` (not `title`), `content` (not `note`), `confidence` (character varying, not integer). If unsure, check `\d altair.second_brain` first. See also `references/second_brain-write-pattern.md`.

⚠️ **altair_intake.py dedup guard**: Running `python3 scripts/altair_intake.py all ...` raises `psycopg2.errors.RaiseException: DUPLICATE GOAL` when a goal with that title already exists (goal_dedup_guard). It does NOT silently skip or partially write — it raises and exits with error. On duplicate, either locate the existing goal or write directly to `public.second_brain` via psql.

**Permission fix needed if `successbrian` lacks access:**
```sql
GRANT ALL ON SCHEMA altair TO successbrian;
GRANT USAGE ON SEQUENCE altair.issues_id_seq TO successbrian;
```

### 6. Daily Huddle Cron Pattern

For agents needing daily Altair alignment:

```python
cronjob(action='create', name='agent-name-daily-huddle',
  schedule='15 8 * * *',  # staggered: 8:15, 8:30, 8:45
  prompt='''DAILY REPORT — 8:XXam CT:
1. Pipeline status: [metrics]
2. Enrichment/quality: [output]
3. Blockers: [API, perms, queue]
4. Training needs: [adjustments]
5. Next 24h focus: [targets]

Write to knowledge_bridge target='altair' AND target='owner'.
Check altair.second_brain for priorities.
Sonic down = use free models only (nemotron-3-ultra:free chain).''',
  skills=['second-brain'])
```

## Pitfalls to Avoid

- ❌ Logging retired-lane (DeepSeek) balance as an issue
- ❌ Using `kilo-auto/free` in any agent config
- ❌ Using `ollama` in any agent config (until Brian says)
- ❌ Forgetting to update systemd service HERMES_HOME/HERMES_PROFILE after rename
- ❌ Not granting schema permissions for altair.issues writes
- **Create SBOS tasks without linking to altair.issues**
- **Silent heartbeats — always report WHY if no activity**
- **Assuming gateway restart fixes config — must restart for new config.yaml**
- **Using psql without explicit `-h 127.0.0.1 -p 5432`** — default socket is PgBouncer (:6432), not PostgreSQL (:5432). The Unix socket at `/var/run/postgresql/.s.PGSQL.6432` is PgBouncer. If you get `connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed`, you're at the wrong socket. Fix: `PGHOST=127.0.0.1 PGPORT=5432 psql` or always specify `-h 127.0.0.1 -p 5432`.
- **Querying cross-database tables with qualified names** — `ecosystem_central.public.successbrian_outbox` fails with "cross-database references are not implemented". Query from the correct DB: `psql -d ecosystem_central`, then use unqualified table name.
- **Assuming column names without checking** — always `SELECT column_name FROM information_schema.columns WHERE table_name='X'` before querying a new table. Example: `successbrian_outbox` has `message_text` (not `message`) and NO `status` column.
- **Assuming a single agent name** — agents may write under multiple names in the outbox. Meghan writes as both `meghan` AND `meghan-alpha`. Always check for variant names when an agent seems quiet.
- **Using `execute_code` for DB queries in cron jobs** — BLOCKED with "arbitrary subprocess risk" in cron mode. Use `terminal` with `psql -h 127.0.0.1 -p 5432` directly.
- **Assuming execute_code works in cron context** — It does NOT. All cron-mode DB and system queries must use `terminal` + `psql`/`curl` directly. Verify with a simple command before building multi-step queries.
- **Assuming all pipeline tables are in one database** — `monitoring_system_health`, `production_hourly`, `pipeline_throughput`, `pipeline_health`, and `velocity_events` are in `ecosystem_central`; `knowledge_bridge` and `agent_dreams` are in `altair`. Query with `psql -d ecosystem_central` then unqualified table names.
- **`ecosystem.revenue` does NOT exist** — if querying revenue, use `public.revenue_events` and `public.revenue_velocity` in `ecosystem_central` (both 0 rows Sep 19 — pipeline is DEAD, not empty). Revenue tracking is DealsDesk's domain; ecosystem analysis excludes revenue per Brian's directive.
- **Ecosystem Analysis Engine**: `/home/successbrien/scripts/ecosystem_analysis.py` — daily decision support (NOT revenue, NOT huddle tasks). Verified 23/23 ALL PASS via `tempfile.NamedTemporaryFile` pattern (Sep 19). Covers inference (llama-server/Ollama, Colibri tiers), hardware (builds, X79 parts), infrastructure (content pipeline, KB unread), DECISIONS_NEEDED list. NO OLMoE 7B — verified 0 matches in both databases. Colibri = bigger smarter models per Brian directive. Session detail: `references/ecosystem-analysis-engine.md`

## PostgreSQL Connection Rules (Sep 16)

**Two ports — NEVER use the socket:**

| Port | What | Auth |
|------|------|------|
| `:5432` | Direct PostgreSQL | `PGPASSWORD=''` or empty works |
| `:6432` | PgBouncer pooler | Requires `PGUSER=successbrian` (trust auth) |

**Always**: `PGHOST=127.0.0.1 PGPORT=5432 psql -d <db>` — avoids socket confusion entirely.

**Cross-DB tables**: `successbrian_outbox` → query via `psql -d ecosystem_central` then `SELECT ... FROM public.successbrian_outbox` (unqualified name).

**Schema verification**: Before querying any table you haven't queried this session:
```sql
SELECT column_name FROM information_schema.columns WHERE table_name='X' ORDER BY ordinal_position;
```
LLMs guess wrong column names ~80% of the time.

## Verification Commands

```bash
# Gateway status
systemctl is-active hermes-gateway-<name> && systemctl is-enabled hermes-gateway-<name>

# A2A registration
curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}' | python3 -c "import json,sys; d=json.load(sys.stdin); print('enrichment-people' in d.get('result',{}).get('agents',{}))"

# Config verification
grep -r "kilo-auto/free\|ollama" ~/.hermes/profiles/*/config.yaml && echo "FAIL: forbidden patterns found"

# Load check
cat /proc/loadavg
```

### 7. :30 Heartbeat Analysis Protocol

Runs at :30 past every hour. Structured ecosystem health check pushing to Redis outbox.

**Checks (in order):**
1. **DealsDesk**: `SELECT COUNT(*) FROM successbrian_outbox WHERE agent='dealsdesk' AND created_at >= NOW()-'24h'::interval;` + `ps aux | grep dealsdesk_agent`
2. **PostgreSQL**: `ps aux | grep memory_writer | awk '{print $3}'` — flag if >3 procs at >80%. Also check active queries: `SELECT pid, state, now()-xact_start FROM pg_stat_activity WHERE state != 'idle';`
3. **successbrian-svc**: `systemctl is-active successbrian-svc` + `redis-cli LLEN successbrian:outbox` (should be 0)
4. **Meghan**: Meghan writes under TWO agent names — `meghan` (legacy, often stale) AND `meghan-alpha` (current, active). Query BOTH:
   ```sql
   SELECT agent, COUNT(*) FROM successbrian_outbox WHERE agent IN ('meghan','meghan-alpha') AND created_at >= NOW()-'24h'::interval GROUP BY agent;
   ```
5. **AnythingLLM**: `curl -s -o /dev/null -w "%{http_code}" http://localhost:3000` + `ps aux | grep "node.*index.js" | grep anything`

**⚠️ DB PATH**: Direct SQLite queries to AnythingLLM must use `/home/successbrian/anything-llm/server/storage/anythingllm.db`. The path `/home/successbrian/anything-llm/storage/anythingllm.db` is a 0-byte stub — using it will fail with "no such table."
6. **Resources**: `df -h /`, `free -g`, `uptime` (load avg)
7. **Redis**: `redis-cli LLEN successbrian:outbox`, `redis-cli LLEN successbrian:inbox`

**Output format**: Push analysis summary as priority=2 to `successbrian:outbox`. Push each question as SEPARATE priority=3 messages. Report fixes applied. Flag items <80% confidence as questions.

**Redis push**: Use Python redis library (not redis-cli `-a` flag) — see `references/heartbeat-redis-push-sep2026.md` for the exact pattern.

**DB routing**: Query `successbrian_outbox` from `ecosystem_central` (`psql -d ecosystem_central`), NOT via cross-DB reference from `altair`. Use `PGHOST=127.0.0.1 PGPORT=5432 psql -d ecosystem_central` to avoid socket confusion.

**Fix what you can**: Kill stuck processes (zombie workers, idle-in-transaction DB connections). Anything 80%+ confident.

**Reference**: See `references/postgres-memory-writer-monitoring.md` for the memory_writer explosion diagnostic pattern.

### 8. Enrichment Scraper Watchdog Check Pattern

When checking on enrichment scraper processes (e.g., `thatsthem_slow_scraper`, `vera_enricher`):

```bash
# 1. Check process — may return multiple PIDs (one may be zombie)
pgrep -f <script_name>

# 2. Verify each PID is actually alive
ps -p <PID> -o pid,stat,etime,pcpu,rss,comm
# Stat 'Z' = zombie (already exited, not reaped). Ignore.

# 3. If not running, restart
nohup python3 <script_path> --immediate > <log_path> 2>&1 &

# 4. If running, log PID, elapsed time, tail the log
tail -5 <log_path>
# Log timestamps like [00:20:08] are internal counters, not wall clock.

# 5. Alpha vs Zero: both run at 1 req/min simultaneously — no staggering needed
# (different public IPs)
```

**Common gotcha**: `pgrep` may return a PID that has already exited (zombie). Always verify with `ps -p`. See `references/watchdog-check-pattern.md` for a worked example.

### 3e. Deep Research Pipeline Monitoring

When Daily Intel Comparison reports "no digs in last 24h", the deep research pipeline is dormant. Diagnose and recover:

**Quick check** — run these via terminal + psql:
```sql
SELECT status, count(*) FROM public.deep_research_ideas GROUP BY status;
SELECT count(*) FROM public.deep_research_ideas WHERE status='selected' AND selected_date < CURRENT_DATE - INTERVAL '3 days';
SELECT status, count(*) FROM altair.serendipity_captures GROUP BY status;
```

**Common root causes:**
1. `altair-deep-research-daily` cron missing from crontab (most common — check `crontab -l`)
2. 42+ ideas stuck in 'selected' status — research workers not invoked
3. All serendipity captures completed, no new pending captures

**Recovery:**
1. Move orphaned selected → submitted: `UPDATE public.deep_research_ideas SET status='submitted', selected_date=NULL WHERE status='selected' AND selected_date < NOW() - INTERVAL '3 days';`
2. Run pick-top: `cd /home/dealsdesk/scripts && python3 submit_research_idea.py pick-top --limit 4`
3. Trigger deep_research_worker.py or research_orchestrator.py on top-priority selected idea

**Full diagnostic**: See `references/deep-research-pipeline-check.md` for complete health check reference.

## References

- `references/watchdog-check-pattern.md` — Worked example: enrichment scraper process check (pgrep → ps → log → report)
- `references/deep-dig-sep12-2026.md` — Full session transcript and findings
- `references/agent-rename-workflow.md` — oliabo-chicago → enrichment-people complete steps
- `references/deepseek-fallback-chain.md` — Authorized free model list
- `references/issues-protocol.md` — altair.issues + SBOS linking protocol
- `references/postgres-memory-writer-monitoring.md` — Postgres memory_writer explosion diagnostic
- `references/pipeline-health-check-sep2026.md` — Pipeline health check protocol with full table schemas
- `references/deep-research-pipeline-check.md` — Diagnostics when daily deep research cycle isn't running (no digs in 24h)
- `references/heartbeat-redis-push-sep2026.md` — Redis outbox push pattern for :30 heartbeats
- `references/model-health-check-pattern.md` — KiloCode model fleet health check process (run, compare delta, push to AnythingLLM, report on degradation)