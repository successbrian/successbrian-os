# Phase 4 SBOS Deployment Patterns (Sep 14 2026)

## Overview
This session deployed a comprehensive Phase 4 SBOS plan with:
- **6 Initiatives** (23-28): Revenue Pipeline, Content Factory, Social Media, Affiliate Integration, Ecosystem Hygiene, Vibe Coding
- **41 Goals** (1638-1678): Distributed across 6 initiatives
- **80 Tasks**: Linked to goals with valid task_type and worker_type
- **6 Graph Nodes**: In public.graph_nodes with kind='operation'
- **8 Graph Edges**: In public.graph_edges with edge_type feeds/monetizes

## Key Constraint Learnings

### Graph Nodes
```sql
-- public.graph_nodes.kind CHECK constraint:
-- 'activity', 'revenue_stream', 'operation', 'build', 'gate', 'audience', 'campaign', 'channel', 'content'
-- Use 'operation' for initiative nodes (NOT 'initiative')
INSERT INTO public.graph_nodes (name, kind, description, status)
VALUES ('Revenue Pipeline Completion', 'operation', 'SBOS Initiative 23', 'active');
```

### Goals Table
```sql
-- Columns: id, title, description, status, priority, source, source_id, created_by, completed_at, created_at, updated_at, progress_pct, initiative_id, computed_progress_pct, task_count, active_task_count
-- NO lead_agent column - use created_by
-- Status: active, completed, cancelled, blocked (NOT planning)
-- Priority: low, medium, high, critical
```

### Initiatives Table
```sql
-- Type: ongoing, finite (NOT planning)
-- Status: planning, active, gated, blocked, archived
-- Columns: id, name, description, type, status, priority, lead_agent, created_by, budget_amount, budget_spent, budget_period, currency, created_at, updated_at, graph_node_id, target_date, progress_pct, success_metrics, computed_progress_pct, goal_count, active_goal_count
```

### SBOS Tasks
```sql
-- source_entity_type: goal, project, initiative, cron, n8n, manual, agent, task, todo
-- task_type: goal_step, standalone, recurring, cron, n8n_workflow, n8n_node
-- worker_type: MUST match public.delegation_worker_types exactly
-- Valid worker_types: altair, analyst, dealsdesk, dealsdesk-vision, decision-gate, developer, enrichment-orchestrator, fixer, graph-architect, monitor, n8n-builder, oliabo-lead, orchestrator, revenue-scanner, scout, writer
```

### Graph Edges
```sql
-- edge_type: feeds, monetizes, depends_on, blocked_by, runs_through
-- Use 'feeds' for initiative workflow flow
-- Use 'monetizes' for revenue relationships
INSERT INTO public.graph_edges (from_node_id, to_node_id, edge_type, weight)
SELECT gn1.id, gn2.id, 'feeds', 0.9
FROM public.graph_nodes gn1, public.graph_nodes gn2
WHERE gn1.name = 'Revenue Pipeline Completion' AND gn2.name = 'Content Factory Deployment';
```

## Verification Queries

### Initiatives
```sql
SELECT id, name, type, stream_name, priority, lead_agent, progress_pct 
FROM public.initiatives WHERE id BETWEEN 23 AND 28 ORDER BY id;
```

### Goals Distribution
```sql
SELECT initiative_id, COUNT(*) 
FROM public.goals WHERE id BETWEEN 1638 AND 1678 
GROUP BY initiative_id ORDER BY initiative_id;
-- Expected: 23:9, 24:10, 25:5, 26:5, 27:6, 28:6 = 41
```

### Tasks per Initiative
```sql
SELECT i.name, COUNT(s.id) 
FROM public.initiatives i
LEFT JOIN public.goals g ON g.initiative_id = i.id
LEFT JOIN sbostasks s ON s.goal_id = g.id AND s.source_entity_type IN ('task', 'n8n-goal', 'auto')
WHERE i.id BETWEEN 23 AND 28
GROUP BY i.id, i.name ORDER BY i.id;
-- Expected: 23:23, 24:21, 25:8, 26:7, 27:9, 28:12 = 80
```

### Graph Nodes
```sql
SELECT id, name, kind FROM public.graph_nodes 
WHERE name IN ('Revenue Pipeline Completion', 'Content Factory Deployment', 
    'Social Media Intelligence & Distribution', 'Affiliate Program Integration & Monetization', 
    'Ecosystem Hygiene & Autonomous Operations', 'Vibe Coding Enterprise - 40+ Sites');
```

### Graph Edges
```sql
SELECT ge.id, gn1.name as source, gn2.name as target, ge.edge_type, ge.weight
FROM public.graph_edges ge
JOIN public.graph_nodes gn1 ON gn1.id = ge.from_node_id
JOIN public.graph_nodes gn2 ON gn2.id = ge.to_node_id
WHERE gn1.name IN ('Revenue Pipeline Completion', 'Content Factory Deployment', 
    'Social Media Intelligence & Distribution', 'Affiliate Program Integration & Monetization', 
    'Ecosystem Hygiene & Autonomous Operations', 'Vibe Coding Enterprise - 40+ Sites');
```

## Common Pitfalls (All encountered and resolved this session)

1. **graph_nodes.kind = 'initiative'** → FAILS constraint → Use 'operation'
2. **goals.lead_agent** → DOES NOT EXIST → Use 'created_by'
3. **sbostasks.task_type = 'shell'/'sql'/'http'** → FAILS constraint → Use valid enum
4. **sbostasks.worker_type = 'content'/'monetization-specialist'** → FAILS FK → Use delegation_worker_types
5. **initiatives.type = 'planning'** → FAILS constraint → Use 'ongoing' or 'finite'
6. **goals.status = 'planning'** → FAILS constraint → Use 'active'
7. **FK on sbostasks.goal_id** → Requires goal to exist first
8. **Graph edges** → Require both source and target nodes to exist first

## 4-Week Execution Plan (from HEARTBEAT.md)

### Week 1: Revenue Pipeline (Initiative 23)
- Oliabo FastAPI endpoint (09:00 cron)
- n8n webhooks → Systeme.io + ClientForce
- 6-email Oliabo automation
- Got Backup automation + affiliate registration
- Launch jacking pipeline
- Revenue dashboard

### Week 2: Content Factory (Initiative 24)
- blog-specialist agent deployment
- Video pipeline (one-command)
- Self-built engines: CapCut, Canva, Clipping
- AEO JSON-LD on all blogs
- 100 blog clusters in blog_manager
- Hostinger → Proxmox migration plan

### Week 3: Social + Affiliate (Initiatives 25-26)
- X/Instagram mapping (4x/day)
- Hub-and-spoke distribution
- Social monetization workflow
- 10 affiliate programs registration
- Attribution cascade verification
- Bonus packages (FE + OTO)
- Launch jacking automation engine
- Evergreen SEO planner

### Week 4: Hygiene + Vibe Coding (Initiatives 27-28)
- brian_todo worker_type (340 rows)
- Autonomous daemons (monitor + executor)
- Budget auto-rebalance cron
- Proxmox provisioning API
- Failure thresholds in fix-registry
- Affiliate API credentials
- 5 base templates
- Spec generator n8n workflow
- Vibe coder agent (Kilo free)
- Auto-deploy pipeline
- 43 sites across 7 categories