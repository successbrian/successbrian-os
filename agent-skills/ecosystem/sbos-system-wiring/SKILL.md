---
name: sbos-system-wiring
description: Wiring and verifying SBOS systems with autonomy rules.
version: 2026-09-20
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS System Wiring

Wire, expand, and verify SBOS systems: dashboards, databases, graph models, tracking.

## Autonomy Rules

**Don't block on Brian's pending items.** Log them, assume he'll do them, keep digging past them. Only flag as truly blocking if it's a hard physical dependency.

**Research before asking.** Check DB and filesystem before building anything new. Don't build parallel things for what already exists.

**Trace data flow for black-box problems.** Metrics normal but outputs zero → trace source → format → destination. Bug at the broken hop.

**90%+ confidence → act.** Do it unless it might break something running.

**Read exactly what Brian says — don't conflate, don't jump ahead.** Separate items stay separate until Brian links them. (Corrected Sep 14: merged 2027 speaking event with 2028 guitar performance incorrectly.)

**Daily proactive schedule check.** Every session: run `check_brian_schedule.sh now`, note conflicts, flag upcoming hard deadlines, surface funding prerequisites. Don't wait to be asked.

**Concise questions only.** When asking Brian, max 3 options, 1-2 sentences each. No long dialogues. (Corrected Sep 14: user said "you need to not have such a long dialogue.")

**Verify before acting on implications.** If Brian says "X needs funding," don't assume timeline — confirm. If calendar says "move Sept-Oct," don't assume it's happening — check funding + prerequisites. (Corrected Sep 14: calendar entry was aspirational, not funded.)

## Pitfalls

- **Memory_writer permissions**: No USAGE on successbrian_os/people/altair by default. Grant via: `sudo -u postgres psql -d ecosystem_central -c "GRANT USAGE ON SCHEMA X TO memory_writer;"`
- **memory_writer user may not exist on K11/Node Zero**: When deploying services to remote nodes like Node Zero (K11), the `memory_writer` database user may not exist on the remote system. Verify user existence via `SELECT usename FROM pg_user WHERE usename = 'memory_writer';` and consider using `postgres` superuser with peer auth (Unix socket) or TCP with .pgpass file as alternatives.
- **Pydantic List[dict] rejects None**: Model default `= []`, handler guard `if items is None: items = []`. asyncpg returns None for empty json_agg.
- **asyncpg vs psycopg2 JSON**: Test both — different return types for json_agg.
- **Graph kind constraint**: Only: activity, revenue_stream, operation, build, gate, audience, campaign, channel, content.

## Verification Template
1. `compile(src, fname, "exec")` for all modified .py files
2. Model accepts real AND empty/None variants
3. JSON round-trips
4. SQL runs with service account creds
5. Returns expected columns
6. Empty results don't crash (test WHERE 1=0)

## Universal Webhook Gateway Integration

**Purpose:** Single ingress for all external webhooks (DealsDesk, GitHub, Stripe, Telegram, Email, n8n, generic) with declarative routing to n8n, internal handlers, A2A, knowledge_bridge, HWQ.

**Database Schema (deployed):**
- `webhook_sources` — 7 default sources (dealsdesk, github, stripe, telegram, email, n8n, generic)
- `webhook_routes` — Declarative rules with JSONPath matching, priority-based routing
- `webhook_events` — Immutable event log with idempotency keys
- `webhook_dispatch_log` — Full audit trail of every dispatch
- `webhook_sync_state` — Polling checkpoints for non-webhook sources
- `financial_blockers` extended with `dealsdesk_listing_id`, `dealsdesk_grade`, `webhook_event_id`
- `revenue_events` / `revenue_velocity` — Revenue velocity tracking

**Routing Rules (4 DealsDesk routes configured):**
| Priority | Trigger | Actions |
|----------|---------|---------|
| 100 | deal.graded grade A/A+ | n8n workflow + knowledge_bridge alert + create_financial_blocker |
| 90 | vision.analyzed GPU detected | knowledge_bridge alert + create_financial_blocker |
| 80 | deal.sold | update_revenue_velocity + n8n post-sale + knowledge_bridge |
| 50 | pipeline.stalled | HWQ task + knowledge_bridge |

**Gateway Deployment Target (current):** Node Zero (A2A hub on 100.118.196.66:18087, n8n on localhost:5678). **Future target:** Node Echo (FastAPI on port 8080 + n8n on 5678 + PostgreSQL + Redis) — not yet built as of Sep 20 2026.

**Key Design Decisions:**
- Single entry point: `POST /webhook/{source}` with HMAC verification per source
- Raw payload persisted before routing (audit + replay)
- 202 Accepted immediately (async processing via background tasks)
- Rules stored in DB — no code deploy for new routes
- n8n handles complex workflows; gateway handles fast-path internal handlers
- Idempotency keys from source headers (X-Delivery-ID) or payload

## Lyra SBOS Automation Layer (Added Sep 14 2026)

**Purpose:** Lyra (Hermes Agent on Alpha SBOS) manages the SBOS execution layer via custom Python modules and systemd services. The system automates more each day via a self-improving daily loop.

### Architecture
- Lyra stays a Hermes Agent (profile: `~/.hermes/profiles/lyra/`)
- Custom SBOS tools live in `~/.hermes/profiles/lyra/scripts/sbos/`
- Shared DB pool: `sbos_db.py` (pgBouncer-aware, env-based creds)
- All modules importable by any profile: `sys.path.insert(0, '/home/successbrian/.hermes/profiles/lyra/scripts/sbos')`

### Modules (8 files, all syntax-verified)
| Module | Function |
|--------|----------|
| `sbos_db.py` | DB connection pool (pgBouncer TRANSACTION pooling) |
| `health_check.py` | 15-min structured health check (load, mem, disk, services, n8n, pgBouncer) |
| `fix_registry.py` | Query/execute fix-registry entries |
| `systemd_control.py` | systemd unit status/restart/start/stop/enable/disable/logs |
| `gateway_control.py` | Gateway health/restart/replace/list |
| `kanban_operate.py` | Kanban create/assign/status/list/cleanup/complete |
| `config_operate.py` | Config get/set/validate/diff |
| `alert_escalate.py` | Escalate to Brian/Meghan → dream + knowledge_bridge |

### Automation Services (systemd)
| Service | Timer | Purpose |
|---------|-------|---------|
| `hermes-lyra-gateway.service` | — | Runs Lyra Hermes gateway |
| `lyra-15min-health.service` | `lyra-15min-health.timer` (every 15 min) | 15-min health check + auto-fix |
| `lyra-automation-loop.service` | `lyra-automation-loop.timer` (7:00 AM) | Daily automation analysis + fix proposals |

**Deploy:** `sudo bash /home/successbrian/deploy_lyra_sbos.sh`

### Automation Loop — Self-Improving Each Day
The daily automation loop (`automation_loop.py`) runs at 7:00 AM and:
1. Analyzes 24h of health check patterns
2. Proposes new fix-registry entries for recurring issues
3. Creates kanban tasks for patterns needing human attention
4. Recommends threshold adjustments
5. Executes active auto-fixes for current issues
6. Logs everything to `/home/successbrian/.hermes/profiles/lyra/state/automation_loop.log`

**Result:** The system automates more each day — new patterns detected → new auto-fixes added → less manual intervention needed.

### Lyra SOUL.md Integration
Updated with SBOS tool commands, service table, and deploy command. MODE A/B/C now reference `sbos_systemd`, `sbos_kanban_operate`, `sbos_alert`, `sbos_health_check`, `sbos_fix_registry`, `sbos_gateway_control`, `sbos_config_operate`.

## References
- `references/verification-template.py` — standalone script for dashboard endpoint verification (syntax, model, JSON, SQL).
- `references/webhook-gateway-architecture.md` — full architecture doc with DB schema, routing, n8n integration
- `references/webhook-gateway-migrations.sql` — complete SQL migrations for all tables
- `references/lyra-sbos-automation.md` — Lyra SBOS integration architecture
- `references/lyra-automation-loop.md` — Daily automation loop design
- `references/lyra-15min-health.md` — 15-min health check service design
- `references/altair-lyra-integration.md` — Deep integration design: A2A↔Lyra↔SBOS with Node Echo clarification
