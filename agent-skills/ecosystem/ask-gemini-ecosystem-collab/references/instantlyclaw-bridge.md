# InstantlyClaw Agent Army — Bridge Architecture (Round 8)

**Context:** Brian can spin up unlimited OpenClaw agents on InstantlyClaw.com. Altair trains and coordinates them. Brian never one-on-one trains an agent again.

## Bridge: n8n Webhook Relay on VPS

No terminal access to AWS = no SSH, no file drops, no scripts. **All communication goes through n8n on the VPS.**

```
Outbound: n8n POSTs to InstantlyClaw REST API 
  → includes: lead data, task prompt, SOP reference
  → Bearer auth token
  
Inbound: OpenClaw agents POST JSON results
  → to: http://[vps-ip]:5678/webhook/openclaw-result
  
Database: n8n reads/writes successbrian_os on K11-Alpha
  → bots never touch database directly
```

## Training: Broadcast SOPs, Inject Per-Execution

- **Global knowledge:** one set of core SOPs in AnythingLLM workspace
- **Per-execution:** n8n injects lead record (name, company, last touch) + relevant SOP snippet into API payload
- Agent executes with global logic applied to individual state
- **Zero 1-on-1 training required**

## Scale & Coordination

| Role | What They Do |
|------|--------------|
| Altair | Manager of queues. Evaluates aggregate metrics. Tunes global SOPs. Never monitors individual conversations. |
| n8n | Handles all concurrency. Locks leads in database. Routes tasks to agents. Collects results. |
| InstantlyClaw agents | Execute tasks. POST results. Never touch database. |

**Concurrency cap:** 15-20 active agents per campaign/channel (not 100).

**Row-level locking in PostgreSQL:**
```sql
SELECT * FROM leads WHERE status = 'pending'
LIMIT 1 FOR UPDATE SKIP LOCKED;
```
When a bot claims a lead, DB marks `status = 'processing'` — invisible to other 99 agents.

## Minimum Viable Bridge (3 Components)

1. **n8n Dispatcher Workflow (VPS):** Scheduled trigger → query PG for `status = 'pending'` → lock row → POST to InstantlyClaw Gateway URL with lead data + prompt
2. **OpenClaw Webhook Output Skill (InstantlyClaw):** Bot formats outreach result as JSON → POSTs to `http://[vps-ip]:5678/webhook/openclaw-result`
3. **n8n Receiver Workflow (VPS):** Webhook Trigger catches bot response → writes to `successbrian_os.logs` → marks lead `status = 'completed'` → drops follow-ups to outbox

## Rollout Plan

| Timeframe | Action |
|-----------|--------|
| Week 1 (Crew 2 shifts) | Build n8n webhook relay + OpenClaw webhook output skill |
| Week 1 (Sat Pow Wow) | First 10-agent test on 1,000 Fresno leads |
| Week 2 (Sun Mega Drive) | Review results with Gemini, tune SOPs, scale to 50+ agents |
