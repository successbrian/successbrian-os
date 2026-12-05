---
name: kilo-sbos-integration
description: Kilo Code + SBOS — ACP server, context, DB, HWQ, knowledge.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Kilo Code CLI + SBOS Deep Integration

## Vision

Kilo becomes a **first-class SBOS worker** — knows ecosystem, accesses DBs, uses A2A, respects dual-layer knowledge, plugs into HWQ/n8n/graph.

---

## Integration Layers

### 1. ACP Server Mode (Persistent Agent)

```bash
kilo acp --port 7332 --hostname 0.0.0.0
```

Altair delegates via ACP (JSON-RPC): session mgmt, tool calls, streaming, multi-agent handoff.

### 2. Context Injection at Startup

Auto-generated context file with:
- Current initiative + active goals
- My worker type + capabilities
- Relevant graph nodes (feeds/depends_on)
- Key second_brain entries
- Assigned HWQ task

```bash
python3 /home/successbrian/scripts/generate_kilo_context.py --session "$SESSION_ID" > "/tmp/kilo-context-$SESSION_ID.md"
kilo run --session <id> --prompt "$(cat /tmp/kilo-context-$SESSION_ID.md)\n\nTASK: ..."
```

### 3. Database Access from Kilo

Read-only credentials for ecosystem_central, leads_db, people_unified:

```python
import os, psycopg2
from psycopg2.extras import RealDictCursor

DB_URL = os.environ.get("SBOS_DB_URL")

def sbos_query(sql, params=None):
    with psycopg2.connect(DB_URL, cursor_factory=RealDictCursor) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
```

### 4. Knowledge Write-Backs

```python
def sbos_write_dream(summary, learnings, decisions, tags=None):
    sbos_exec("""INSERT INTO altair.agent_dreams (agent_name, summary, learnings, decisions, tags, created_at)
                 VALUES ('kilo-vibe-coder', %s, %s, %s, %s, NOW())""",
              (summary, learnings, decisions, tags or ['kilo','vibe','v11']))

def sbos_broadcast(subject, message, urgency='normal', target='all'):
    sbos_exec("""INSERT INTO altair.knowledge_bridge (sender, target, subject, message, urgency, created_at)
                 VALUES ('kilo-vibe-coder', %s, %s, %s, %s, NOW())""",
              (target, subject, message, urgency))

def sbos_second_brain(topic, content, category='devops', tags=None, confidence=0.9):
    sbos_exec("""INSERT INTO altair.second_brain (topic, content, category, tags, confidence, verification_status, created_at)
                 VALUES (%s, %s, %s, %s, %s, 'agent_consensus', NOW())""",
              (topic, content, category, tags or [], confidence))

def sbos_complete_task(task_id, result_data, status='completed'):
    sbos_exec("""UPDATE successbrian_os.high_volume_work_queue
                 SET status=%s, result_data=%s, completed_at=NOW() WHERE id=%s""",
              (status, json.dumps(result_data), task_id))

def sbos_push_anythingllm(workspace_slug, title, content, metadata=None):
    import requests
    api_key = os.environ.get("ANYTHINGLLM_API_KEY")
    requests.post(f"http://localhost:3001/api/v1/workspace/{workspace_slug}/documents",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"title": title, "content": content, "metadata": metadata or {}})
```

### 5. Worker Registration

```sql
INSERT INTO public.delegation_worker_types (name, description, capabilities, model_preference, max_concurrent, created_at)
VALUES ('kilo-vibe-coder', 'Kilo Code CLI for v11 projects',
  '["code","refactor","test","scaffold","review","architecture","migrate","debug"]',
  'kilo-auto/balanced', 3, NOW())
ON CONFLICT (name) DO UPDATE SET capabilities=EXCLUDED.capabilities;
```

### 6. Graph Topology

```sql
INSERT INTO public.graph_nodes (label, node_type, description, metadata, created_at)
VALUES ('Kilo Vibe Coder', 'worker', 'Kilo Code CLI headless agent',
  '{"worker_type":"kilo-vibe-coder","transport":"acp","port":7332}', NOW());

-- Edges: Operations(2) → Kilo → N8N Automations(16) → DealsDesk Vision Grader(65)
```

---

## Startup Script

`/home/successbrian/scripts/kilo-sbos-worker.sh` — starts ACP server with full SBOS context.

---

## Delegation Pattern (Altair → Kilo)

```python
def delegate_to_kilo(task_description, context=None, session_id=None):
    msg = {"jsonrpc":"2.0","method":"session/create","params":{"prompt":f"{context}\n\nTASK: {task_description}","session_id":session_id},"id":1}
    # POST to http://localhost:7332/acp or stdio
    return result
```

---

## Verification Checklist

- [ ] `kilo acp` server runs (systemd)
- [ ] SBOS context injects (initiative/goals/graph)
- [ ] Kilo reads ecosystem_central DB
- [ ] Kilo writes agent_dreams on completion
- [ ] Kilo broadcasts knowledge_bridge
- [ ] Kilo writes second_brain
- [ ] Kilo marks HWQ complete with results
- [ ] Kilo pushes to AnythingLLM
- [ ] Worker type registered
- [ ] Graph node + edges created
- [ ] HWQ assigns to kilo-worker

---

## Status

| Component | Status |
|-----------|--------|
| Kilo CLI installed | ✅ v7.1.9 |
| Auth configured | ✅ Kilo Gateway oauth |
| ACP server tested | ⏳ |
| SBOS context injection | ⏳ |
| DB access from Kilo | ⏳ |
| Worker registration | ⏳ |
| Graph integration | ⏳ |
| HWQ integration | ⏳ |
| AnythingLLM push | ⏳ |