# Post-Huddle Learning Protocol (Aug 16, 2026)

**Mandatory after every huddle** — both agents and the ecosystem must learn.

## Implementation: run_huddle.py v2

Located at: `/home/successbrian/.hermes/profiles/altair/skills/huddle-system/scripts/run_huddle.py`

### Post-Huddle Hook (after `run_huddle` completes)

```python
# POST-HUDDLE: Update both agents' MEMORY.md
all_decisions = []
all_tasks = []
for turn in history:
    for line in turn["content"].splitlines():
        if line.startswith("DECISION:"):
            all_decisions.append(line[len("DECISION:"):].strip())
        elif line.startswith("TASK:"):
            all_tasks.append(line[len("TASK:"):].strip())

learnings = extract_huddle_learnings(session_id, left_agent, right_agent, topic, history)

# Update both agents' MEMORY.md
update_agent_memory(left_agent, learnings, topic)
update_agent_memory(right_agent, learnings, topic)

# Broadcast to knowledge_bridge for ecosystem-wide learning
all_agents = [left_agent, right_agent, "dealsdesk", "oliabo-lead", "trafficstreemz", "vera", "meghan-alpha", "real-estate-intel", "lyra"]
broadcast_knowledge_bridge(left_agent, all_agents, topic, learnings, all_decisions, all_tasks)
broadcast_knowledge_bridge(right_agent, all_agents, topic, learnings, all_decisions, all_tasks)

# Write agent_dreams for overnight CEO review
write_agent_dream(left_agent, topic, learnings, all_decisions, all_tasks, right_agent)
write_agent_dream(right_agent, topic, learnings, all_decisions, all_tasks, left_agent)

# Detect follow-up huddles needed
followups = detect_followup_huddles(left_agent, right_agent, topic, all_decisions, all_tasks)
if followups:
    print(f"FOLLOWUP_HUDDLES_NEEDED: {json.dumps(followups)}")
```

### Key Functions Added

| Function | Purpose |
|----------|---------|
| `load_profile_memory(agent)` | Read agent's MEMORY.md |
| `save_profile_memory(agent, content)` | Write agent's MEMORY.md |
| `extract_huddle_learnings(session_id, left, right, topic, history)` | Parse DECISION:/TASK: lines from history |
| `update_agent_memory(agent, learnings, topic)` | Append learnings to MEMORY.md with timestamp |
| `broadcast_knowledge_bridge(source, targets, topic, learnings, decisions, tasks)` | Write to altair.public.knowledge_bridge (schema: target, source, message) |
| `write_agent_dream(agent, topic, learnings, decisions, tasks, counterpart)` | Write to altair.public.agent_dreams (training_topic=INTEGER, key_findings=JSONB) |
| `detect_followup_huddles(left, right, topic, decisions, tasks)` | Scan for cross-VP keywords, return list of needed follow-ups |

### Database Schema Notes

**altair.public.knowledge_bridge** (existing):
```sql
target TEXT, source TEXT, message TEXT, created_at TIMESTAMPTZ
```

**altair.public.agent_dreams** (existing):
```sql
agent TEXT, category TEXT, training_topic INTEGER, title TEXT, content TEXT, key_findings JSONB, metadata JSONB
```

### Cross-VP Keyword Map (for followup detection)

```python
cross_vp_keywords = {
    "dealsdesk": ["pricing", "deal", "flip", "grade", "procurement", "hardware", "eBay"],
    "oliabo-lead": ["geographic", "expansion", "campaign", "edina", "dallas", "phoenix", "lead", "enrichment"],
    "trafficstreemz": ["traffic", "conversion", "webinar", "trial", "GHT", "GotBackup", "Systeme.io", "ContactFlow"],
    "vera": ["enrichment", "holehe", "maigret", "social", "verify", "pipeline"],
    "meghan-alpha": ["strategic", "budget", "revenue", "priority", "resource", "approval"],
    "real-estate-intel": ["real estate", "property", "cash buyer", "lead", "opportunity"],
    "lyra": ["infrastructure", "monitoring", "health", "service", "gateway", "cron"],
}
```

### Pitfall — Confabulation from SOUL.md

Agents treat SOUL.md as ground truth. **Always verify** claimed capabilities (AnythingLLM workspaces, DB tables, cron jobs) against reality before trusting. The TrafficStreemz agent claimed workspace #15 existed — it didn't.

### Verification Script

`scripts/verify_post_huddle_learning.py` — ad-hoc test that validates all 5 post-huddle operations work.