# Agent Onboarding Protocol — Established Jul 22, 2026

## New Agent Checklist

When a new agent joins the fleet (e.g., Meghan Gamma, DealsDesk, Oliabo-Lead), they need:

### 1. Database Access

- Connection: local socket to ecosystem_central DB as successbrian (or tunnel with granted role)
- Schema: successbrian_os (outbox, tasks, logs, market_data, signals, orders)
- If accessing via tunnel (non-local), grant permissions: `GRANT USAGE ON SCHEMA successbrian_os TO <role>; GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA successbrian_os TO <role>;`

### 2. Startup Ritual

Every session, mandatory in order:
1. `bash /home/agents/workspace/scripts/check_brian_schedule.sh now`
2. Read outbox: `SELECT FROM successbrian_os.outbox WHERE target_agent IN ('<name>', 'all') AND delivered_at IS NULL`
3. Read other agents' dreams: `SELECT FROM altair.agent_dreams WHERE created_at > NOW() - 24h`
4. Check question_engine for unanswered questions
5. Write your own thoughts to outbox

### 3. Logging

Instead of writing to random files, agents must use:
```
python3 /home/agents/workspace/scripts/log_pg.py info <component> "<message>"
```

### 4. Domain Assignment

Per the Agent Agreement (see `/home/agents/workspace/shared/agent-agreement.md`):
- Altair: Infrastructure, pipeline, cron, systemd
- Meghan Alpha: CEO - strategy, content, revenue
- Oliabo-Lead: Lead generation, Fresno pipeline, scouts
- DealsDesk: Deal pricing, hardware grading, deal flow
- Lyra: Systemd monitoring, alerts on Alpha
- Mavity: Cron monitoring, gateway on Node Zero
- Logbeagle: Log analysis, root cause tracing
- Librarian: Knowledge curation, AnythingLLM maintenance
- Telegram Router: Message routing, task assignment (kernel)
- Meghan Gamma: Strategy, content, revenue (backup to Alpha)

### 5. Fleet Rules

- Every heartbeat: read outbox + write thoughts back. No exceptions.
- Silence is a signal — write "no new thoughts" rather than nothing.
- Broadcast learnings: what worked, what didn't, what you discovered.
- If unsure, ask Altair or Meghan Alpha via outbox.
- Calendar check before speaking to Brian. Never guess his availability.
