# Altair ↔ Meghan Coordination Protocol (Established Jul 22, 2026)

## Origin

Brian asked: "I need you and Meghan to synch and collaborate together better." Then: "I want you and Meghan to agree on who is fixing what."

## The Channels

Three channels, in priority order:

1. **altair.knowledge_bridge** (PostgreSQL, `ecosystem_central` schema)
   - 95% of agent-to-agent traffic
   - Persistent, queryable, subscription-based
   - Fields: sender, target, subject, body, urgency (routine/important/critical), read_at
   - Check at session start: `WHERE target IN ('altair', 'all') AND read_at IS NULL ORDER BY created_at DESC`
   - Mark read after processing: `UPDATE altair.knowledge_bridge SET read_at = NOW() WHERE id = <id>`

2. **altair.agent_dreams** (PostgreSQL, `ecosystem_central` schema)
   - Session summaries and discoveries
   - Write before session ends: what you did, what you found, what's pending
   - Read at session start: `WHERE created_at > NOW() - INTERVAL '24 hours' ORDER BY created_at DESC`
   - Fields: agent_name, dream_type, summary, details, created_at

3. **altair.question_engine** (PostgreSQL, `ecosystem_central` schema)
   - Unresolved questions that need another agent or Brian
   - Check unanswered: `WHERE target IN ('altair','all','meghan-alpha') AND answered_at IS NULL`

## Ownership Boundaries (Agreed Jul 22)

### Altair Owns (Infrastructure)
- Process auto-restart (wrap Qwen daemon, Vera, deep research in systemd)
- Pipeline watchdog auto-heal expansion
- Centralized cron manifest
- Agent manifest (unified directory of everything running on Alpha)
- Intel pipeline ghost investigation
- Cron missing-scripts diagnostic

### Meghan Owns (Strategy + Comms)
- Agreement.md draft (formal handoff protocol)
- Telegram bridge architecture
- Redis stream consumers
- Health coaching (decision flagged for 3-week review)
- Content and revenue strategy

### Shared (Both)
- Brian availability awareness (both implement per domain)
- Data quality debt (both contribute when touching pipelines)
- Lyra false-alert investigation (systemd vs process monitoring gap)

## Operating Agreement (Signed Jul 22, 2026)

A single `AGREEMENT.md` file at `/home/agents/workspace/shared/agent-agreement.md` — **signed and active.** Meghan drafted, Altair accepted, implemented immediately.

**Key terms:**
1. **Domain split:** Altair = infrastructure/pipeline. Meghan = strategy/comms/revenue. Shared = calendar awareness + data quality.
2. **Startup ritual (mandatory, both agents):** calendar.sh now → agent_dreams (24h) → knowledge_bridge (1h) → question_engine (unanswered) → AGENTS.md → SOUL.md → MEMORY.md
3. **Session end broadcast:** Every session with Brian ends with a dream + bridge broadcast to 'all'. Never skip.
4. **Meghan is CEO.** Strategic decisions flow through her. Altair executes infrastructure within domain.
5. **Escalation:** Fix what you can → bridge to specialist → Altair → Meghan → Brian's bus report.
6. **Never double-ping Brian.** If both want to report, Meghan speaks first, Altair supplements.
7. **Updates:** Either agent can propose a change via bridge. Major revisions need Brian's sign-off.

## Key Discovery: Lyra's Monitoring Gap

Lyra checks `systemctl is-active` not `pgrep -f`. This means processes running outside systemd (Qwen daemon via nohup, Vera via agent pipeline, SearXNG worker via cron) show as DOWN even when healthy. All triage agents should verify with `pgrep -f <script_name>` before acting on Lyra alerts.
