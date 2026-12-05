# Kilo-SBOS Integration Wiring — Session 2026-09-14

## Integration Architecture

### ACP Server Mode (Persistent Agent)
```bash
kilo acp --port 7332 --hostname 0.0.0.0
```
- **Lifecycle**: Altair manages — starts on-demand via SSH, keeps running, restarts via systemctl if needed
- **Discovery**: Kilo writes ACP URL to `public.graph_nodes.metadata` → Altair reads dynamically
- **Auth**: Tailscale mesh + mTLS (self-signed CA, Ansible-managed, 90-day cron rotation)
- **SBOS Context Injection**: `generate_kilo_context.py` injects initiative/goals/graph/second_brain/HWQ at session start
- **Node Affinity**: Project-level routing (contactflowcrm → X79-1, SBOS core → Echo, etc.) — deferred until scaling patterns emerge
- **Training Path**: See `references/training-goal.md` (free-llm-routing skill) — Week 4 (Kilo CLI), Week 7 (ACP/JSON-RPC), Weeks 9-10 (Ansible/systemd)

### Worker Registration
```sql
INSERT INTO public.delegation_worker_types (name, description, capabilities, model_preference, max_concurrent, created_at)
VALUES ('kilo-vibe-coder', 'Kilo Code CLI for v11 projects',
  '["code","refactor","test","scaffold","review","architecture","migrate","debug"]',
  'kilo-auto/balanced', 3, NOW())
ON CONFLICT (name) DO UPDATE SET capabilities=EXCLUDED.capabilities;
```

### Graph Topology
```sql
INSERT INTO public.graph_nodes (label, node_type, description, metadata, created_at)
VALUES ('Kilo Vibe Coder', 'worker', 'Kilo Code CLI headless agent',
  '{"worker_type":"kilo-vibe-coder","transport":"acp","port":7332,"acp_url":"http://kilo-acp.alpha.sbos:7332"}', NOW());

-- Edges: Operations(2) → Kilo → N8N Automations(16) → DealsDesk Vision Grader(65)
```

### Knowledge Write-Back Patterns for Kilo Workers
```python
# Agent dreams
INSERT INTO altair.agent_dreams (agent_name, summary, learnings, decisions, tags, created_at)
VALUES ('kilo-vibe-coder', %s, %s, %s, %s, NOW())

# Knowledge bridge (fleet broadcast)
INSERT INTO altair.knowledge_bridge (sender, target, subject, message, urgency, created_at)
VALUES ('kilo-vibe-coder', %s, %s, %s, %s, NOW())

# Second brain (verified learnings)
INSERT INTO altair.second_brain (topic, content, category, tags, confidence, verification_status, created_at)
VALUES (%s, %s, %s, %s, %s, 'agent_consensus', NOW())

# HWQ completion
UPDATE successbrian_os.high_volume_work_queue
SET status=%s, result_data=%s, completed_at=NOW() WHERE id=%s

# AnythingLLM push
POST http://localhost:3001/api/v1/workspace/{slug}/documents
```

### Delegation Pattern (Altair → Kilo)
```python
def delegate_to_kilo(task_description, context=None, session_id=None):
    msg = {"jsonrpc":"2.0","method":"session/create",
           "params":{"prompt":f"{context}\n\nTASK: {task_description}","session_id":session_id},"id":1}
    # POST to http://localhost:7332/acp or stdio
    return result
```

### Verification Checklist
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