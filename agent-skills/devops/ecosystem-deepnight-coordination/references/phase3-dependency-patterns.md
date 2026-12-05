# Phase 3 Dependency Conflict Examples — July 11, 2026 Summit

Real dependency conflicts detected during the July 11 summit. Use as pattern reference.

## Example 1: Universal Bottleneck

**lead-capture-specialist** — AgentScore 4.0(C), 0 tasks completed, but 10+ agents list it as dependency:
dealsdesk, general-scout, instagram-scraper, gotbackup, muncheye, oliabo-drjerry-zoom, 
oliabo-edina, oliabo-lead, real-estate-lead, vera

**Pattern match:** 5+ dependents, score <10

**Resolution:** Created dev_task #88 assigning altair to reactivate lead-capture-specialist as P0 priority.

## Example 2: Degraded Deadlock

Three agents all degraded, each depending on the other:
- altair (degraded) → depends on meghan, lyra
- lyra (degraded) → depends on altair, meghan
- meghan (degraded) → depends on altair, lyra

**Pattern match:** Circular dependency + all degraded

**Resolution:** Escalated to Brian for manual bootstrap. Brian must manually revive ≥2 agents to break the loop.

## Example 3: Dead Dependency

**analytics-specialist** — AgentScore 1.0(C), 0 tasks. dealsdesk (9689 score, 4830 tasks) depends on it.

**Pattern match:** Dependent is active (score >100), dependency is effectively dead (score <5, 0 tasks)

**Resolution:** Created dev_task #91 to restore analytics→dealsdesk data pipeline. Alternative: fold analytics into dealsdesk directly.

## Example 4: Orphan Producer

**monetization-specialist** — Active (Score 5.0/B), depends on dealsdesk and meghan, but NO agent lists monetization-specialist as their dependency.

**Pattern match:** Agent's output has zero downstream consumers

**Resolution:** Wire monetization-specialist output into meghan CEO dashboard and dealsdesk revenue attribution.

## Example 5: Brittle Chain

**oliabo-lead** — Master coordinator depending on oliabo-edina (B, 5.0) and oliabo-drjerry-zoom (C, 4.0). 7 additional oliabo locations dormant.

**Pattern match:** Coordinator with 3+ sub-agents where 75% are dormant

**Resolution:** Consolidate oliabo to 2-3 active locations. Retire dormant locations. Make oliabo-lead self-sufficient.

## SQL Patterns Used

### Commitments batch insert (active agents):
```sql
INSERT INTO summit.commitments (agent_name, priority_1, priority_2, priority_3, dependencies) VALUES 
('agent', 'priority 1', 'priority 2', 'priority 3', ARRAY['dep1','dep2']);
```

### Training gaps scoring:
```sql
INSERT INTO summit.training_gaps (agent_name, gap, impact, proposed_fix, scored_by, dev_task_created) VALUES
('agent', 'gap description', 'HIGH: impact description', 'fix description', 'Altair', false);
```

### Dev task creation:
```sql
INSERT INTO altair.dev_tasks (created_by, assigned_to, priority, category, title, description, suggested_fix, status, impact_estimate) VALUES
('summit', 'altair', 'high', 'training', 'title', 'description', 'fix steps', 'pending', 'impact estimate');
```
