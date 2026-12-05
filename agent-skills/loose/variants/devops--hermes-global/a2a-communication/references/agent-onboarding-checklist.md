# Agent Onboarding Checklist

When a new Hermes agent profile is built (e.g. by Meghan) and needs to be
wired into the ecosystem, follow this checklist. The profile typically starts
barebones — a `config.yaml` with the model and skills declared, but no
SOUL.md, no AGENTS.md, and minimal cron jobs.

## Step 1: Locate and Inspect the Profile

Profiles live under `~/.hermes/profiles/<name>/`.

```bash
ls -la ~/.hermes/profiles/<name>/
```

Check for:
- `config.yaml` — model, provider, skills declared
- `SOUL.md` — identity document (usually missing)
- `AGENTS.md` — startup behavior (usually missing)
- `cron/jobs.json` — scheduled tasks (may have 1-2 minimal jobs)
- `memories/` — persistent memory directory

## Step 2: Create SOUL.md

The SOUL.md defines the agent's identity, purpose, and operational rules.
Key sections needed:
- **Identity** — Who the agent is, where it lives
- **Primary Mission** — What the agent does 24/7
- **Database Schema** — What PG tables it reads/writes
- **Priority Queue** — Tasks ranked by urgency
- **Communication** — A2A protocol for reports
- **Tool Capabilities** — What it can do and which tools to use

## Step 3: Create AGENTS.md

Follow the pattern from the main AGENTS.md. Key startup behavior:
1. Read SOUL.md first
2. Read recent memory
3. Check A2A inbox for directives from altair or meghan-alpha
4. Execute the cron task

## Step 4: Register on A2A Hub

**IMPORTANT:** The register method uses `agentId` (camelCase), NOT `name`.

```bash
curl -s -X POST "http://100.118.196.66:18087" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc":"2.0",
    "method":"agents/register",
    "params":{
      "agentId":"<profile-name>",
      "host":"k11-alpha",
      "role":"<role>",
      "metadata":{"capabilities":["<cap1>","<cap2>",...]}
    },
    "id":1
  }'
```

**Capabilities to declare** depend on the agent's tools. Common ones:
- `follower_scraping` — Instagram follower extraction
- `profile_extraction` — social profile metadata
- `bio_analysis` — bio keyword scanning
- `social_graph_mapping` — connection mapping
- `lead_enrichment` — OSINT enrichment
- `MLM_identification` — MLM/distributor detection

## Step 5: Test A2A Heartbeat

Heartbeat will return `-32004 "Agent not found"` but it's a **spurious error**.
The agent IS registered. Verify with `agents/list` instead:

```bash
curl -s -X POST "http://100.118.196.66:18087" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/heartbeat","params":{"agent_id":"<name>"},"id":1}'

# Verify actual status
curl -s -X POST "http://100.118.196.66:18087" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}' \
  | python3 -c "import json,sys; d=json.load(sys.stdin); a=d.get('agents',{}).get('<name>',{}); print(json.dumps(a,indent=2))"
```

## Step 6: Deploy Cron Jobs

Set up at minimum:
1. **Heartbeat cron** — every 2-3 min to stay active on the hub
2. **Primary work cron** — frequency based on the agent's task (15min to 2h)
3. **A2A poll cron** — check for incoming directives

The profile's cron jobs live in `~/.hermes/profiles/<name>/cron/jobs.json`.
When writing from a *different* profile's session (e.g. default profile),
use the `cross_profile=true` flag on write operations.

**Cron job design for cron-driven agents:**
```json
{
  "jobs": [
    {
      "id": "<name>-heartbeat",
      "name": "A2A Heartbeat + Inbox Check",
      "schedule": {"expr": "*/3 * * * *"},
      "profile": "<name>",
      "prompt": "Heartbeat on the A2A hub. Poll for messages. Execute any directives received.",
      "repeat": 0,
      "skills": ["scout"]
    },
    {
      "id": "<name>-primary-task",
      "name": "Primary Pipeline Task",
      "schedule": {"expr": "0 */2 * * *"},
      "profile": "<name>",
      "prompt": "Execute your primary pipeline task. Check sbos.tasks for pending assignments. Report results.",
      "repeat": 0,
      "skills": ["scout"]
    }
  ]
}
```

## Step 7: Wire SBOS Tasks

If the agent is taking over tasks from another agent:
```sql
UPDATE sbos.tasks
SET assigned_to = '<new-agent>', updated_at = now()
WHERE assigned_to = '<old-agent>'
  AND status = 'pending';
```

If creating new tasks:
```sql
INSERT INTO sbos.tasks (goal_id, title, description, assigned_to, assigned_by, priority, batch)
VALUES (
  (SELECT id FROM sbos.goals WHERE ...),
  '<task-title>',
  '<task-description>',
  '<new-agent>',
  'altair',
  '<priority>',
  '<batch-name>'
);
```

## Step 8: Send Initial Directive via A2A

First dispatch should include the agent's full mission:
```json
{
  "sender": "altair",
  "to": "<new-agent>",
  "payload": {
    "type": "directive",
    "mission": "<mission-name>",
    "priority": "critical",
    "tasks": [
      {"id": "task-1", "action": "...", "target": "..."},
      {"id": "task-2", "action": "...", "target": "..."}
    ],
    "report_to": "meghan-alpha",
    "deadline": "YYYY-MM-DD"
  }
}
```

## Step 9: Notify Stakeholders

Send status update to meghan-alpha and/or lyra confirming the agent is online:
```json
{
  "sender": "altair",
  "to": "meghan-alpha",
  "payload": {
    "type": "status_update",
    "message": "Agent <name> wired up. Registered on A2A hub, SOUL.md created, N cron jobs deployed, SBOS tasks reassigned, first directive dispatched."
  }
}
```

## Pitfalls

1. **`agentId` NOT `name`** — Registration uses camelCase `agentId`. Other methods use snake_case `agent_id`. If you get `-32001: "agentId required"`, check you're using the right field name.

2. **Heartbeat error is spurious** — Returned -32004 "Agent not found" means nothing. Check `agents/list` for the real status.

3. **Cross-profile writes** — When modifying a different profile's files from your current session, you need `cross_profile=true` on write operations. The soft guard will reject writes to `~/.hermes/profiles/<other>/...` without it.

4. **Cron jobs.json loses formatting** — The cron system overwrites `jobs.json` when it schedules/deletes jobs. Any extra fields or custom formatting you add may be stripped. Stick to the documented JSON schema.

5. **No re-registration needed on heartbeat** — The heartbeat failing with an error doesn't mean registration failed. Don't re-register in a loop — it creates duplicate entries in the hub's agent list.
