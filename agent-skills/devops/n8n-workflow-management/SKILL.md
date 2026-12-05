---
name: n8n-workflow-management
description: Build, import, and manage n8n workflows in the SuccessBrianOS ecosystem — covers direct DB import, webhook registration, API auth patterns, and troubleshooting for n8n v2.x.
version: 1.0.0
author: Altair / SuccessBrianOS
tags: [n8n, workflow, automation, database, webhook]
related_skills: [dealsdesk-ecosystem, ecosystem-orchestration, hermes-profile-management]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# n8n Workflow Management

Manage n8n workflows on SuccessBrianOS nodes — build JSON payloads, import via direct DB insert, and troubleshoot webhook registration.

## Target Instances

| Node | Address | Port | DB Path |
|------|---------|------|---------|
| **Node Zero** (srv1485029, Hostinger VPS) | 100.118.196.66 | 5678 | `/root/.n8n/database.sqlite` (SQLite, bare-metal systemd) |

**Runtime correction (verified Sep 2026):** n8n on Node Zero is a **bare-metal systemd service** (`n8n.service`), NOT a Docker container. It uses **SQLite**, not a Postgres backend. Do not call Node Zero "K11-ALPHA"; K11-ALPHA is a separate machine/concept (Alpha SBOS at 100.118.53.47). Verify the current host address before using it rather than inferring it from a hostname or stale documentation.

**Node Zero n8n verification (Sep 2026):**
- `n8n.service` is enabled and active on Node Zero (PID 3303159, 2+ days uptime)
- Port: 5678
- Database: `/root/.n8n/database.sqlite` (4.3 GB SQLite)
- Workflows: 16 total (11 active, 5 inactive) — CRM + Penny + Crypto + YouTube pipelines
- **No MSV/Redis/Vera workflows deployed yet** — these are goals under N8N Automations initiative (ID 16)
- Node Zero configuration is at `/root/.n8n/config`; do not assume Docker/Postgres credentials or containers

**ARCHIVED / HISTORICAL (but still running locally):** The `references/n8n-fresno-aug2026-state.md` and `references/docker-postgres-n8n.md` documents describe a Docker/Postgres n8n instance on **K11-ALPHA** (this machine, not Node Zero). Despite being labeled archived, the `n8n-fresno` Docker container still runs locally on K11-ALPHA serving the Fresno landing infrastructure (port 5678). It was restarted via `docker restart n8n-fresno` as of 2026-09-16. Use `docker restart n8n-fresno` (NOT `systemctl restart n8n` — no systemd unit). See `references/n8n-fresno-local-docker.md`. **Do not confuse with Node Zero's bare-metal n8n** (100.118.196.66:5678, systemd, SQLite). The only PRODUCTION n8n for SBOS workflows remains the bare-metal systemd service on Node Zero.

## Workflow Import via Direct DB Insert

**Runtime and authority boundary (VERIFIED Sep 2026):**
Node Zero has exactly **one** n8n instance: bare-metal, systemd-managed (`n8n.service`), SQLite at `/root/.n8n/database.sqlite`. **Never create a duplicate Docker n8n instance.** Never conflate Node Zero (`srv1485029`, Hostinger VPS, `100.118.196.66`) with Alpha SBOS (`100.118.53.47`).

SBOS initiative hierarchy (`public.initiatives`, `public.goals`, `public.graph_nodes`, `public.graph_edges`) lives in `ecosystem_central` on Alpha SBOS — Node Zero's SQLite stores workflow state, not initiative records. When creating initiatives, verify the live Alpha schema first; goal status values are `active`, `completed`, `cancelled`, or `blocked` (no `planning`).

**Verified runtime check (run before every deploy):**
```bash
ssh root@100.118.196.66 'hostname; systemctl is-active n8n.service; systemctl is-enabled n8n.service; test -f /root/.n8n/database.sqlite && echo "DB_EXISTS"'
# Expected: srv1485029, active, enabled, DB_EXISTS
```

Session-specific scope details: `references/node-zero-sbos-scope.md`. Full initiative inventory and architecture: `references/n8n-automations-initiative-2026-09.md`.

**For DB-imported workflows**, n8n v2.x uses JWT auth, not N8N_API_KEY env var. The REST API returns `401 Unauthorized` if the API key is wrong or missing; the X-N8N-API-KEY header must match the key stored in `user_api_keys`. For SQLite-based Node Zero n8n, retrieve keys and update password hashes via `ssh root@100.118.196.66 'sqlite3 /root/.n8n/database.sqlite "..."'` — not via Docker exec or Postgres shell.

Required tables: workflow_entity, workflow_history, shared_workflow (all three required for webhook registration).

**NOTE:** The `references/n8n-fresno-aug2026-state.md` and `references/docker-postgres-n8n.md` documents describe a Docker/Postgres n8n instance that **no longer exists**. They are retained for historical reference only. All current operations target the bare-metal Node Zero SQLite instance.

## Target Instances

When the n8n REST API auth is broken (v2.x uses JWT, not N8N_API_KEY env var), import workflows directly into the SQLite database.

### Required Tables

A workflow must have entries in THREE tables for webhooks to register properly:

1. **workflow_entity** — main workflow record
2. **workflow_history** — version history entry (required for activeVersionId to work)
3. **shared_workflow** — project/role mapping (required for workflow activation)

### workflow_entity Schema

```sql
CREATE TABLE workflow_entity (
  id VARCHAR(36) PRIMARY KEY,
  name VARCHAR(128) NOT NULL,
  active BOOLEAN NOT NULL,
  nodes TEXT,
  connections TEXT,
  settings TEXT,
  staticData TEXT,
  pinData TEXT,
  versionId VARCHAR(36) NOT NULL,
  triggerCount INTEGER DEFAULT 0,
  meta TEXT,
  parentFolderId VARCHAR(36),
  createdAt DATETIME(3) NOT NULL,
  updatedAt DATETIME(3) NOT NULL,
  isArchived BOOLEAN NOT NULL DEFAULT 0,
  versionCounter INTEGER NOT NULL DEFAULT 1,
  description TEXT,
  activeVersionId VARCHAR(36),
  nodeGroups TEXT NOT NULL DEFAULT '[]'
);
```

### workflow_history Schema

```sql
CREATE TABLE workflow_history (
  versionId VARCHAR(36) PRIMARY KEY,
  workflowId VARCHAR(36) NOT NULL REFERENCES workflow_entity(id),
  authors VARCHAR(255) NOT NULL,
  createdAt DATETIME(3) NOT NULL,
  updatedAt DATETIME(3) NOT NULL,
  nodes TEXT NOT NULL,
  connections TEXT NOT NULL,
  name VARCHAR(128),
  autosaved BOOLEAN NOT NULL DEFAULT 0,
  description TEXT,
  nodeGroups TEXT NOT NULL DEFAULT '[]'
);
```

### shared_workflow Schema

```sql
CREATE TABLE shared_workflow (
  workflowId VARCHAR(36) NOT NULL REFERENCES workflow_entity(id),
  projectId VARCHAR(36) NOT NULL,
  role TEXT NOT NULL,
  createdAt DATETIME(3) NOT NULL,
  updatedAt DATETIME(3) NOT NULL,
  PRIMARY KEY (workflowId, projectId)
);
```

## Import Procedure

1. Generate workflow JSON with proper node structure
2. Insert into `workflow_entity` with a UUID for `id` and `versionId`
3. Insert matching entry into `workflow_history` with same `versionId` as `workflowId`
4. **Insert into `shared_workflow`** with the project's `projectId` (find from existing entries) and role `workflow:owner`
5. Set `workflow_entity.activeVersionId` to the `workflow_history.versionId`
6. Set `workflow_entity.active = 1`
7. Restart n8n service to register webhooks

## Pitfall: Webhooks Not Registering After DB Insert

If webhook endpoints return 404 after DB insert + restart, check in this order:

1. **Missing shared_workflow entry** — n8n v2.x requires a shared_workflow entry with role `workflow:owner` for the workflow to be activated. Without it, you get `EntityNotFoundError: Could not find any entity of type "SharedWorkflow"`. This is the most common cause of 404s after DB insert. Fix:

```sql
-- Find the project's projectId from an existing workflow
SELECT projectId FROM workflow_entity WHERE name LIKE '%Existing Workflow%' LIMIT 1;

-- Insert the missing shared_workflow entry
INSERT INTO shared_workflow (workflowId, projectId, role, createdAt, updatedAt)
VALUES ('<workflow-uuid>', '<project-uuid>', 'workflow:owner', datetime('now'), datetime('now'));
```

2. **Missing workflow_history entry** — n8n v2.x requires a workflow_history entry matching the activeVersionId. Without it, the workflow is skipped during activation.

3. **Wrong activeVersionId** — must match a versionId in workflow_history, not the workflow_entity.id.

4. **n8n not restarted** — webhooks are registered at startup, not on-the-fly.

## API Auth — Two Separate Surfaces (v2.x)

n8n v2.x exposes two completely different auth mechanisms that must NOT be conflated:

**1. Web UI login** (`POST /rest/login`) — basic auth for human users via browser. Returns a session cookie.
- Body: `{"emailOrLdapLoginId":"admin@fresno.local","password":"admin_password"}` (note: field is `emailOrLdapLoginId`, NOT `email`)
- On success: full user object + session cookie in `Set-Cookie`
- Basic auth (`-u "user:pass"`) does NOT work here

**2. REST API** (`/rest/*`) — programmatic access, requires `X-N8N-API-KEY` header.
- The API key is a JWT stored in `user_api_keys` table, NOT the `N8N_API_KEY` env var
- `N8N_API_KEY` in compose only SEEDS key generation; changing it orphans all existing API keys
- Basic auth (`-u "admin:password"`) returns `401 Unauthorized` — it only works for the web UI

```bash
# Get the actual API key from DB
ssh root@100.118.196.66 'sqlite3 /root/.n8n/database.sqlite "SELECT * FROM user_api_keys;"' 2>&1

# Use it
curl -s http://localhost:5678/rest/workflows \
  -H "X-N8N-API-KEY: <key from DB>"    # ← correct header
# NOT: curl ... -u "admin:admin_password"  ← returns 401 on /rest/*
```

**If login says "Wrong username or password" but creds are correct in compose:**
The basic auth password hash in the DB doesn't match the `N8N_BASIC_AUTH_PASSWORD` env var. Compose sets the env var, but the hash in the `user` table was set by a previous run with different credentials and was never updated.

Fix:
```bash
# Generate bcrypt hash (on any python3 host)
python3 -c "import bcrypt; print(bcrypt.hashpw(b'admin_password', bcrypt.gensalt(rounds=12)).decode())"
# → $2b$12$...

# Update DB from inside n8n service
ssh root@100.118.196.66 'sqlite3 /root/.n8n/database.sqlite "UPDATE user SET password = '\''<new_hash>'\'' WHERE email = '\''admin@fresno.local'\'';"' 2>&1
```

**Getting an API key for REST access:**
```bash
# Get API key from Node Zero n8n service
ssh root@100.118.196.66 'sqlite3 /root/.n8n/database.sqlite "SELECT id, name, data, userId, createdAt FROM user_api_keys;"' 2>&1
# Returns id, name, data (the actual JWT key), userId, createdAt

# Use with:
curl -s http://100.118.196.66:5678/rest/workflows \
  -H "X-N8N-API-KEY: <key from DB>"
```

## Webhook URL Format

Production webhooks: `http://<host>:<port>/webhook/<path>`
Test webhooks: `http://<host>:<port>/webhook-test/<path>`

The `<path>` is the `path` parameter set in the webhook node, not prefixed with `/webhook/`.

## Reference: CRM Outreach Workflows (5-Workflow Sequence)

See `references/crm-outreach-workflows.md` for the complete CRM Lead to Outreach Sequence:
1. Lead Capture → Enrichment (webhook: /webhook/lead-new)
2. Enrichment → Scoring (webhook: /webhook/lead-enriched)
3. Scoring → Outreach Trigger (webhook: /webhook/lead-updated)
4. Outreach Execution & Tracking (cron + /crm/touchpoints)
5. Tracking → Conversion (webhook: /webhook/lead-interaction)

All 5 workflows are active in the DealsDesk n8n instance at 82.29.155.117:5678. Webhook registration requires n8n restart after DB insert.

## Task Routing Boundary (Critical)

**Simple tasks → High-Volume Work Queue. Complex tasks → n8n.**

Per Initiative 14 scope: "Clear separation between simple recurring tasks (handled by workers) and complex workflows (handled by cron or n8n)."

| Layer | Handles | Infrastructure |
|-------|---------|----------------|
| **HWQ** (Initiative 14/Operations) | Simple atomic tasks | `successbrian_os.high_volume_work_queue`, gamma-worker |
| **n8n** (Initiative 16) | Complex multi-step workflows | Node Zero bare-metal n8n.service + SQLite |

**HWQ task types:** shell, sql, http, process, monitor
**n8n triggers:** conditional branching, retries, webhooks, visual monitoring, multi-step state

**Decision test:** Before building an n8n workflow, ask: "Could this be a single `task_type` row in `high_volume_work_queue`?" If yes → HWQ, not n8n.

See `references/task-routing-boundary.md` for the full classification table and decision flowchart.

**Verified runtime check (run before every deploy):**
```bash
ssh root@100.118.196.66 'hostname; systemctl is-active n8n.service; systemctl is-enabled n8n.service; test -f /root/.n8n/database.sqlite && echo "DB_EXISTS"'
# Expected: srv1485029, active, enabled, DB_EXISTS
```

### SBOS Schema Integration (Sep 14 2026)
n8n workflows that interact with SBOS tables should reference the **unified calendar/todo/goal/task schema**:
- `calendar_events` — canonical schedule entries (populated from `schedule_registry`)
- `brian_goals` — Brian's personal goals, linked to initiatives
- `projects` — project records, linked to goals/initiatives
- `tasks` — task records, linked to projects/goals/initiatives
- `brian_todo` — todo items, linked to tasks/goals/projects

**Schema DDL note:** `successbrian` holds DML grants but NOT table ownership in `ecosystem_central`. ALTER TABLE, CREATE TABLE with FKs require `sudo -n -u postgres psql`. See `references/sbos-schema-change-ownership-2026-09-14.md`.

**Initiative 16 (N8N Automations) — 10 goals:** MSV Queue Manager, Multi-Source Enrichment, Custom Search Engine, Production Tracker, HWQ Integration, Vera/MSV Special-Case, Rural Freeze Prep, Agent Comms/A2A, Penny/ML Monitoring, Oliabo Email Outreach. Workflows should link `calendar_events.linked_initiative_id = 16` when automating these.

### SBOS Calendar-Todo-Goal-Task Hierarchy
New schema hierarchy (Phase 1+2 deployed):
```
initiatives → brian_goals → projects → tasks → brian_todo
                                  ↓
                          calendar_events (polymorphic links)
```
- `brian_todo.task_id` → `tasks.id` (nullable, optional link)
- `calendar_events` can link to any entity via `linked_entity_type` + `linked_entity_id`, or directly via `linked_task_id`, `linked_todo_id`, `linked_goal_id`, `linked_initiative_id`
- `graph_node_id` on all 5 entity types for topology queries

### MSV Enrichment via n8n (replaces Redis bridge)

MSV enrichment uses n8n instead of Redis for task queuing and execution. The Redis bridge is dead; n8n provides built-in scheduling, retry logic, and visual monitoring. This workflow runs on **Node Zero (srv1485029, 100.118.196.66)** as a bare-metal systemd service with SQLite, NOT on a Docker/Postgres instance. Node Zero is the single n8n host — do not conflate with Alpha SBOS (100.118.53.47).

### Workflow Design

1. **Trigger:** Cron (every 6 hours)
2. **Step 1:** Query `people.tasks` for `task_type='msv_enrich'` and `status='pending'` (batch of 100)
3. **Step 2:** For each pending task, run MSV enrichment (Playwright scraper or API call)
4. **Step 3:** Write results to `people.people`, `people.emails`, `people.phones`
5. **Step 4:** Mark task as `completed`
6. **Step 5:** Log results to `altair.system_logs`

### Deployment

Deploy via direct DB insert to the Node Zero n8n instance (100.118.196.66:5678) using the SQLite insert procedure above. The workflow JSON should use n8n's native Schedule Trigger node and HTTP Request or PostgreSQL nodes for the enrichment steps. Node Zero n8n is a bare-metal systemd service — verify with `systemctl is-active n8n.service` before deploying.

### Key Difference from Redis Pattern

- **Redis:** Tasks pushed to `msv:pending` queue, workers poll and process
- **n8n:** Workflow triggered on schedule, queries pending tasks directly from PG, processes in batches, writes results back to PG
- **No middleware:** n8n replaces both the Redis queue and the bridge daemon

## Engine-as-Backend Orchestration Pattern (Aug 2026)

For performance-critical Python services, use n8n as the orchestrator — NOT as the engine itself. n8n handles what it's good at (triggers, scheduling, chaining, retry, visual monitoring). The Python service handles what n8n is bad at (tight loops, async I/O, token buckets, in-memory dedup). Communication via HTTP Request nodes.

```
n8n Workflow → HTTP Request node → http://localhost:9100/endpoint → JSON response → n8n routing
```

This pattern replaces daemon chains (searxng_worker → results_bridge → processor → watchdog). Instead of daemon-to-daemon coupling with invisible pipe failures, n8n calls a stateless HTTP API and handles retries natively.

### FastAPI Backend Service Deployment (Aug 2026)

When deploying Python HTTP services that n8n will call via HTTP Request nodes:

1. **Dependency Management**: Install packages in the exact virtual environment that will run the service:
   ```bash
   /home/successbrian/dashboard-api/venv/bin/python3 -m pip install psycopg2-binary 2>&1
   ```

2. **Service File Pattern**: Use systemd with these critical parameters:
   ```ini
   [Service]
   Type=simple
   User=successbrian
   WorkingDirectory=/home/successbrian/oliabo-backend
   ExecStart=/home/successbrian/dashboard-api/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
   Restart=always
   RestartSec=5
   Environment=DB_HOST=127.0.0.1
   Environment=DB_NAME=ecosystem_central
   Environment=DB_USER=successbrian
   Environment=DB_PASS=your_actual_password
   Environment=PYTHONUNBUFFERED=1
   ```

3. **Verification Script**: Create a standalone verification script to test connectivity:
   ```bash
   curl -s "http://localhost:8000/health" | python3 -m json.tool
   curl -s -X POST http://localhost:8000/oliabo/funnel/event -H 'Content-Type: application/json' -d '{"tracking_id":"test","event":"open"}' | grep -q '"status":"ok"'
   ```

4. **Dependency Verification**: Before deployment, verify all required packages exist in the venv:
   ```bash
   /home/successbrian/dashboard-api/venv/bin/python3 -c "import fastapi, uvicorn, psycopg2; print('All deps OK')"
   ```

**Pitfall**: Do NOT assume the running venv has all required packages. Always verify with `python3 -c "import <module>"` before deploying. The dashboard-api venv had fastapi/uvicorn but needed psycopg2-binary to connect to the DB. The service started but was unreachable on port 8000 because the database connector was missing. The failure appeared as connection refused until psycopg2 was installed and the service was restarted.

**Pitfall — psycopg2 `cur.lastrowid` returns 0 after INSERT**: After `cur.execute("INSERT INTO ... VALUES (%s, ...)")` followed by `conn.commit()`, `cur.lastrowid` returns `0` (not the new row's ID). Data IS written correctly — only the ID retrieval is broken. Use `RETURNING id` in the SQL and `cur.fetchone()[0]` instead:
```python
cur.execute("""INSERT INTO funnel_events (tracking_id, event, metadata)
               VALUES (%s, %s, %s) RETURNING id""", (...))
conn.commit()
event_id = cur.fetchone()[0]  # correct — NOT cur.lastrowid
```
Silent failure mode: API returns `{"id": 0, ...}` while the DB row exists with a real auto-incremented ID. Hard to detect unless you query the DB directly.

See `references/fastapi-backend-deployment.md` for the complete deployment pattern, verification script, and session-specific error transcript.
See `references/oliabo-funnel-events-deployment.md` for the Oliabo funnel endpoint deployment details and verification pattern.

### Custom Search Engine (intelligence-search-engine)

The planned engine at port 9100 exposes REST endpoints that n8n orchestrates:

```
POST /search              → query → results
POST /company/employees   → name → employee list + socials
POST /identity/resolve    → {A,B} → verdict + confidence
POST /contacts/map        → person → email, phone, WhatsApp, socials
GET  /health              → pool status, rates, uptime, bandwidth mode
GET  /stats/domains       → domain authority scores
```

See the `intelligence-search-engine` skill for the full architecture. This follows the same pattern as MSV enrichment via n8n — a Python service called via HTTP Request nodes, n8n handling scheduling and error recovery.

---

## Node Zero Production Hardening (Sep 2026)

### SQLite Backups
NEVER file-copy or `.backup` the n8n SQLite database while n8n is running in WAL mode — risk of massive corruption. Use `VACUUM INTO` via cron before deployments:

```bash
sqlite3 /root/.n8n/database.sqlite "VACUUM INTO '/path/to/backup.sqlite'"
```

This creates a transactionally consistent clone without locking the active database.

### Prometheus Metrics
Export n8n health data natively. Set environment variables in the systemd service file:

```
N8N_METRICS=true
N8N_METRICS_INCLUDE_QUEUE_METRICS=true
```

This exposes `/metrics` for Prometheus — workflow execution durations, error totals, Bull queue depth. Keep this endpoint locked behind Tailscale.

### API Key Rotation — Header Auth (NOT Personal Access Tokens)
Do NOT rely on n8n Personal Access Tokens for critical inbound webhooks — rotating them breaks external integrations. Instead:

1. Configure Webhook nodes with **Header Auth**
2. Define a static API key via an environment variable stored in your SBOS secrets vault
3. Pass the key via `X-N8N-API-KEY` header in inbound requests

This allows key rotation without breaking webhook endpoints.

### Running n8n SQLite PRAGMAs
n8n uses `better-sqlite3` which does NOT respect environment variables for PRAGMAs. Set them once via CLI:

```bash
sqlite3 /root/.n8n/database.sqlite "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA busy_timeout=30000; PRAGMA cache_size=-32768;"
```

The database permanently inherits these settings. `cache_size=-32768` (32MB) drastically reduces read latency for cron polling.

---

## Activation Pitfall: respondToWebhook Nodes Cause "reading 'map'" Error (Sep 2026)

**Pattern:** When a workflow contains `n8n-nodes-base.respondToWebhook` return nodes (returning a pixel, redirect, or response body) **paired with** `n8n-nodes-base.webhook` trigger nodes, n8n v2.x activation FAILS with:

```
There was a problem activating the workflow: "Cannot read properties of undefined (reading 'map')"
```

The workflow is CREATED successfully but remains `active: false`.

**Confirmed working:** MSV Queue Manager (`lmWgKFv8yrQdpnSA`) — uses webhook triggers + HTTP Request nodes, no `respondToWebhook` return nodes → ACTIVATED fine.

**Confirmed failing:** Oliabo WF1 (`syDmyKVei9VFBMAK`) — uses webhook triggers + `respondToWebhook` for pixel/click return → activation FAILED.

**Workaround:**
1. Deploy the workflow (it will be created with `active: false`)
2. Use `POST /api/v1/workflows/{id}/activate` to attempt activation
3. If activation fails with "reading 'map'" error, replace `respondToWebhook` return nodes with:
   - **For returning binary content (pixel):** Use an HTTP Request node that proxies the content, or handle the response outside n8n
   - **For redirects (302):** Handle the redirect logic in the webhook handler on another service
   - **For simple acknowledgment:** Use `Set` node → HTTP Request node returning JSON instead of `respondToWebhook`
4. Alternatively, split into TWO workflows: one for trigger+processing, one for webhook response

**Deployment command pattern (Node Zero):**
```bash
# Create workflow (omit active, meta, settings — read-only fields)
cat /tmp/workflow.json | curl -s -X POST -H 'X-N8N-API-KEY: n8n_api_b56ebf325cc54ae8a73cca9f09993211' -H 'Content-Type: application/json' --data-binary @- http://localhost:5678/api/v1/workflows

# Activate workflow
curl -s -X POST -H 'X-N8N-API-KEY: n8n_api_b56ebf325cc54ae8a73cca9f09993211' http://localhost:5678/api/v1/workflows/{id}/activate
```

## Worker Orchestration Pattern (Sep 2026)

### Deployment — Ansible + Tailscale
Deploy 16 worker types across heterogeneous hardware via Ansible over Tailscale SSH:

```bash
# Target worker nodes by Tailscale IP
ansible-worker -i tailscale_inventory all -m docker_compose -a "push"
```

Push Docker Compose files and universal environment variables centrally. All nodes share a Tailscale subnet for SSH access.

### Inter-Worker Communication — HWQ Handoffs
**NEVER use direct A2A HTTP for worker handoffs.** If a worker reboots during a handoff, the task is lost.

**Rule:** ALL inter-worker communication drops a JSON payload into `successbrian_os.high_volume_work_queue`. The downstream worker polls the queue and claims it.

```
Orchestrator → INSERT INTO HWQ (task_type, JSON payload) → Worker polls and claims
```

### Health Monitoring — systemd Watchdog
Use native Linux systemd watchdogs combined with `Restart=on-failure` and `RestartSec=10`. Do NOT build custom health endpoints — they introduce unnecessary network overhead.

```ini
[Service]
ExecStart=/usr/local/bin/worker --config /etc/worker/config.yaml
Restart=on-failure
RestartSec=10
WatchdogSec=30
```

---

## llama-server Router Mode (Sep 2026)

For dual model deployment on constrained VRAM (e.g., A2000 12GB with Llama 3.1 8B + LLaVA-NeXT 7B), use llama-server **router mode** with dynamic model loading:

```bash
# Systemd service — DO NOT hardcode model
ExecStart=/usr/local/bin/llama-server --models-dir /path/to/models -c 2048 -ngl 99 --port 8080
```

Load/unload models on-the-fly via HTTP:

```bash
# Load vision model
curl -X POST http://localhost:8080/v1/models/load -d '{"model": "llava-next-7b-q4"}'

# Load LLM
curl -X POST http://localhost:8080/v1/models/load -d '{"model": "llama-3.1-8b-q4"}'

# Unload when done
curl -X DELETE http://localhost:8080/v1/models/llava-next-7b-q4
```

This adds 1-2 seconds of swap latency but **guarantees stability** — simultaneous queries cannot overflow the VRAM buffer. Dynamic loading via router mode is the recommended architecture for A2000 12GB dual deployment.

### Containerize llama-server
Containerize with Docker or Podman using `nvidia-container-toolkit` for GPU passthrough. Route traffic through Tailscale for secure remote access:

```yaml
# docker-compose.yml (DealsDesk worker)
services:
  llama-server:
    image: ghcr.io/ggerganov/llama.cpp:server
    volumes:
      - /path/to/models:/models
      - /etc/localtime:/etc/localtime:ro
    deploy:
      resources:
        reservations:
          devices:
            - capabilities: [gpu]
    ports:
      - 8080:8080
```

---

## Hardware-Specific Deployment Notes

### Precision 3620 (Dell, C236 chipset)
- **No Resizable BAR / Above 4G Decoding** — operates at PCIe Gen 3 only
- **Missing ReBAR only slows model load** — generation speed dictated by A2000 internal bandwidth
- **Ubuntu headless:** `nvidia_drm.modeset=0` in GRUB, `nvidia-smi -pm 1` (persistence mode) required
- **A2000 hard-capped at 70W** via PCIe slot — `nvidia-smi -pl 70` not needed

### AOOSTAR GEM12 Cluster
- **8845HS:** `amd_pstate=active` + `energy_performance_preference=performance`. No manual memory voltage (PMIC JEDEC). BIOS PPT locked to 70W.
- **6900HX:** Dual-channel from harvested 1Rx8 sticks. `amdgpu.ppfeaturemask=0xffffffff` for fan control.
- **OCuLink 4.0 ×4:** 6.5 GB/s sustained — Pipeline Parallelism only (NOT Tensor Parallelism for 70B models)

### Hardware Procurement
- **GEM12+ PRO (8845HS):** AOOSTAR Newegg storefront (warranty)
- **GEM12 MAX barebones (6900HX):** Topton/Chatreey on AliExpress (white-label, cheaper)
- **5600MHz RAM alternatives:** Crucial or Kingston FURY Impact ONLY (1.1V JEDEC). **AVOID G.Skill Ripjaws** (EXPO profiles ignored by AOOSTAR BIOS)
- **Gen4 NVMe:** Solidigm P44 Pro or SK Hynix P41 Platinum (matches Samsung 990 Pro, lower power/heat in mini PCs)

### Monitoring Stack
- **llama-server metrics:** Latest binaries expose Prometheus natively — scrape host port
- **HWQ metrics:** Python script alongside pgBouncer: `SELECT count(*) FROM high_volume_work_queue WHERE status='pending'` → Flask metrics port
- **GPU exporter:** `prometheus-community/nvidia-gpu-exporter` container on Precision 3620 → Grafana (VRAM, temp, power)

## Oliabo Email Infrastructure

See `references/oliabo-email-infrastructure.md` for the full Oliabo outreach stack:
- `outreach_sender.py` — Gmail SMTP sender with queue + SBOS tracking
- `tracking_service.py` on port 8090 — open pixel + click redirect endpoints
- **`/home/successbrian/oliabo-backend/main.py`** on port 8000 — funnel event ingestion API (`POST /oliabo/funnel/event` accepts `{tracking_id, event, metadata}`, logs to `funnel_events` table in ecosystem_central). Service: `oliabo-funnel-events.service` (systemd, enabled, active).
- SBOS tracking tables: `outreach_sends` (empty), `outreach_daily_metrics`, `sbos_goals`
- The core gap: emails go out plain, tracking service exists but receives no data
- n8n's natural role: orchestration layer between the send scripts and the tracking service

## Production Tracking System Integration (Aug 31 2026)

The **production tracking system** (separate from sbos-autonomous-monitor) provides production-vs-target monitoring with auto-reactions. It has its own tables and cron jobs:

### Tables (ecosystem_central.public)
- `production_targets` — metric definitions, hourly/daily targets, goal wiring
- `production_hourly` — per-hour snapshots (bucket, value, attainment, alert status)
- `production_daily` — daily rollups with trend vs 3d/7d averages
- `production_alerts` — active alerts with severity, suggested_action, escalation state

### Scripts (`/home/successbrian/.hermes/scripts/`)
- `production_tracker.py` — hourly collection + daily rollup
  - `python3 production_tracker.py` — collect hourly
  - `python3 production_tracker.py --daily --date today` — daily rollup
- `production_status.py` — agent query tool
  - `production_status.py` — all active goals summary
  - `production_status.py --goal 4` — specific goal with metrics + alerts
  - `production_status.py --alerts` — just active alerts
  - `production_status.py --json` — JSON output
- `production_reactions.py` — auto-fix engine
  - `production_reactions.py --dry-run` — what would fire
  - `production_reactions.py --fix-msv` — restart MSV workers
  - `production_reactions.py --fix-oliabo` — diagnose Oliabo scrapers
  - `production_reactions.py --fix-revenue` — diagnose revenue pipeline

### Cron Jobs (altair profile)
- `production-tracker-hourly` — `5 * * * *` (every hour at :05) — **NOT RUNNING** (last run: None)
- `production-tracker-daily` — `0 1 * * *` (1am daily) — **NOT RUNNING** (last run: None)
- `production-reactions` — `*/15 * * * *` (every 15 min) — **RUNNING** (last: 2026-08-31 02:52:30)

### Current Alerts (8 active as of 2026-08-31 02:11)
| Alert | Current | Target | Severity |
|-------|---------|--------|----------|
| oliabo_leads.leads_produced_hour | 0 | 45 | CRITICAL |
| oliabo_leads.leads_with_email_hour | 0 | 40 | CRITICAL |
| msv_pipeline.msv_lookup_throughput | 316 | 2708 | CRITICAL |
| revenue.revenue_hour | $0 | $6.85 | CRITICAL |
| revenue.revenue_day | $0 | $164 | CRITICAL |
| revenue.deals_sold_24h | 0 | 1 | CRITICAL |
| revenue.flips_day | 0 | 5 | CRITICAL |
| oliabo_leads.leads_total | 17,755 | 50,000 | WARNING |

### Key Insight
The production tracker's own documentation states: "`velocity_events` is dead (25 rows total, last entry July 11). Revenue alerts will always fire until real revenue events are recorded."

### n8n Integration Opportunity
n8n should orchestrate the **email outreach fix** that will make the production tracker's email metrics non-zero:
1. **WF1: Daily Send Orchestrator** — 06:00, 08:00, 10:00, 12:00 (per timezone bucket)
   - Query `outreach.queue` for due sends, filter by lead timezone (6am–2pm local)
   - For each: wrap links, inject tracking pixel, hand off to `outreach_sender.py` (or n8n SMTP node)
   - Update `outreach_daily_metrics.sends`
2. **WF2: Engagement Aggregator** — every 15 min
   - Read `email_recipients` for new opens/clicks since last run
   - Fire `event_stream` events
   - Update `outreach_daily_metrics.opens/clicks`
   - Advance `funnel_entries` for any Edina/Zoom leads
3. **WF3: Event Registration Funnel** — webhook on `/api/register`
   - Receives RSVP from Edina/Zoom landing page
   - Inserts into `funnel_entries` for the event's funnel
   - Fires `event_stream` event with type=`rsvp_confirmed`
4. **WF4: Daily Goal Roll-up** — 23:55 daily
   - Aggregate `outreach_daily_metrics` into `sbos_goals.outreach_sent_total`, `outreach_opens_total`, `outreach_confirmed_total`
   - Post velocity events