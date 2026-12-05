---
name: Kilo Worker Integration Reference
description: Kilo Code CLI worker registration, graph topology, and ACP delegation patterns for SBOS
created: 2026-09-14
---

# Kilo Code CLI Worker + SBOS Integration Reference

## Worker Registration

```sql
INSERT INTO public.delegation_worker_types (name, description, capabilities, model_preference, max_concurrent, created_at)
VALUES ('kilo-vibe-coder', 'Kilo Code CLI for v11 projects',
  '["code","refactor","test","scaffold","review","architecture","migrate","debug"]',
  'kilo-auto/balanced', 3, NOW())
ON CONFLICT (name) DO UPDATE SET capabilities=EXCLUDED.capabilities;
```

## Graph Topology

```sql
-- Node
INSERT INTO public.graph_nodes (label, node_type, description, metadata, created_at)
VALUES ('Kilo Vibe Coder', 'worker', 'Kilo Code CLI headless agent',
  '{"worker_type":"kilo-vibe-coder","transport":"acp","port":7332,"acp_url":"http://kilo-acp.alpha.sbos:7332"}', NOW());

-- Edges: Operations(2) → Kilo → N8N Automations(16) → DealsDesk Vision Grader(65)
INSERT INTO public.graph_edges (from_node_id, to_node_id, edge_type, weight, confidence, notes)
VALUES (2, <kilo_node_id>, 'feeds', 0.8, 'confirmed', 'Operations feeds Kilo worker');

INSERT INTO public.graph_edges (from_node_id, to_node_id, edge_type, weight, confidence, notes)
VALUES (<kilo_node_id>, 16, 'feeds', 0.8, 'confirmed', 'Kilo feeds N8N Automations');
```

## ACP Delegation Pattern (Altair → Kilo)

```python
# Altair calls Kilo ACP server via JSON-RPC
import httpx

async def delegate_to_kilo(task_description: str, context: str = None, session_id: str = None):
    # Read Kilo ACP URL from graph
    acp_url = await db.query("""
        SELECT metadata->>'acp_url' FROM public.graph_nodes
        WHERE label = 'Kilo Vibe Coder'
    """)
    
    async with httpx.AsyncClient() as client:
        # Create session
        resp = await client.post(f"{acp_url}/session/create", json={
            "jsonrpc": "2.0",
            "method": "session/create",
            "params": {
                "prompt": f"{context or ''}\n\nTASK: {task_description}",
                "session_id": session_id
            },
            "id": 1
        })
        session = resp.json()
        
        # Wait for completion (poll or websocket)
        # ...
        return result
```

## SBOS Context Injection (generate_kilo_context.py)

Script at `/home/successbrian/scripts/generate_kilo_context.py` outputs:
- Current initiative + active goals
- Worker type + capabilities
- Relevant graph nodes (feeds/depends_on)
- Key second_brain entries (tags: vibe, coding, kilo, v11)
- Assigned HWQ task (if any)

```bash
python3 /home/successbrian/scripts/generate_kilo_context.py --session "$SESSION_ID" > "/tmp/kilo-context-$SESSION_ID.md"
kilo run --session <id> --prompt "$(cat /tmp/kilo-context-$SESSION_ID.md)\n\nTASK: ..."
```

## Knowledge Write-Backs (from Kilo worker)

```python
# Agent dreams
def sbos_write_dream(summary, learnings, decisions, tags=None):
    sbos_exec("""INSERT INTO altair.agent_dreams (agent_name, summary, learnings, decisions, tags, created_at)
                 VALUES ('kilo-vibe-coder', %s, %s, %s, %s, NOW())""",
              (summary, learnings, decisions, tags or ['kilo','vibe','v11']))

# Knowledge bridge (fleet broadcast)
def sbos_broadcast(subject, message, urgency='normal', target='all'):
    sbos_exec("""INSERT INTO altair.knowledge_bridge (sender, target, subject, message, urgency, created_at)
                 VALUES ('kilo-vibe-coder', %s, %s, %s, %s, NOW())""",
              (target, subject, message, urgency))

# Second brain (verified learnings)
def sbos_second_brain(topic, content, category='devops', tags=None, confidence=0.9):
    sbos_exec("""INSERT INTO altair.second_brain (topic, content, category, tags, confidence, verification_status, created_at)
                 VALUES (%s, %s, %s, %s, %s, 'agent_consensus', NOW())""",
              (topic, content, category, tags or [], confidence))

# HWQ completion
def sbos_complete_task(task_id, result_data, status='completed'):
    sbos_exec("""UPDATE successbrian_os.high_volume_work_queue
                 SET status=%s, result_data=%s, completed_at=NOW() WHERE id=%s""",
              (status, json.dumps(result_data), task_id))

# AnythingLLM push
def sbos_push_anythingllm(workspace_slug, title, content, metadata=None):
    import requests
    api_key = os.environ.get("ANYTHINGLLM_API_KEY")
    requests.post(f"http://localhost:3001/api/v1/workspace/{workspace_slug}/documents",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"title": title, "content": content, "metadata": metadata or {}})
```

## Auth Configuration

- **Transport**: Tailscale mesh (WireGuard encrypted)
- **mTLS**: Self-signed CA, Ansible-managed, 90-day cron rotation
- **Certs**: `/etc/sbos/tls/` (ca.crt, ca.key, kilo-alpha.crt, kilo-alpha.key, altair.crt, altair.key)
- **ACLs**: Tailscale policy controls access (only Altair can reach Kilo ACP)

## Service Management

- **Systemd**: `/etc/systemd/system/kilo-acp.service` (user=successbrian, Restart=on-failure)
- **Lifecycle**: Altair manages — starts on-demand via SSH, keeps running, restarts via systemctl if needed
- **Port**: 7332 (bound to 0.0.0.0, Tailscale ACLs restrict access)
- **Node**: Currently Alpha (100.118.53.47), moving to Echo

## Free Models Available (17 verified Sep 2026)

```
kilo/cohere/north-mini-code:free
kilo/dots-studio/dots-3-note-preview:free
kilo/inclusionai/ling-3.0-flash-fin:free
kilo/inclusionai/ling-3.0-flash-sante:free
kilo/inclusionai/ling-3.0-flash-vl:free
kilo/liquid/lfm-2.5-2.6b:free
kilo/nex-agi/nex-n2.5-mini:free
kilo/nex-agi/nex-n2.5-pro:free
kilo/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free
kilo/nvidia/nemotron-3-super-120b-a12b:free
kilo/nvidia/nemotron-3-ultra-550b-a55b:free
kilo/nvidia/nemotron-3.5-content-safety:free
kilo/nvidia/nemotron-3.5-lightning:free
kilo/poolside/laguna-s-2.1:free
kilo/poolside/laguna-xs-2.1:free
kilo/stepfun/step-3.7-flash:free
kilo/thinkingmachines/inkling-small:free
```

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