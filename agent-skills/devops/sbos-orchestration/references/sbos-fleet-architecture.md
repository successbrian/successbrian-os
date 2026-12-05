# SBOS Multi-Agent Fleet Architecture

Specialized autonomous operators (not generic workers) coordinated via A2A + PostgreSQL. Learnt from CrewAI text-only agents (zero tool access → zero real output).

## Topology

```
Gateway/Orchestrator (altair) ──A2A──→ Specialized Agents
       │                                       │
       ├── meghan-fixer-1 (developer/fixer)   │
       ├── meghan-writer-1 (content/writer)   │
       ├── oliabo-lead (analyst/research)     │
       ├── vera (enrichment/QA)              │
       └── lyra (coordinator/routing)        │
                 │                             │
            PostgreSQL (PG-first state)  ←─────┘
```

## Agent Roles (Bounded Capability)

| Agent | Role | Real Tools | Limits |
|-------|------|-----------|--------|
| altair | Lead Orchestrator | Skills, PG, A2A, dream/handoff | 5 concurrent, 30s exec |
| meghan-fixer-1 | Developer/Fixer | Terminal, git, systemd, PG | 3 concurrent, needs terminal |
| meghan-writer-1 | Content Writer | AnythingLLM, file write, PG | 4 concurrent, needs LLM |
| oliabo-lead | Lead Analyst | Web search, API, PG | 5 concurrent, needs LLM |
| vera | Enrichment Specialist | Enrichment APIs, PG | 3 concurrent, needs LLM |
| lyra | Coordinator | A2A, PG, calendar | 2 concurrent, needs A2A |

## Shared State (PG-First)

All agents read/write the same PostgreSQL tables — no silos:
- `successbrian_os.tasks` — primary queue (claimed via UPDATE...RETURNING, no SELECT-then-UPDATE race)
- `public.goals` → `public.projects` → `successbrian_os.tasks` — hierarchy
- `public.system_operations_log` — audit trail (every action logged)
- `altair.second_brain` — persistent memory
- `knowledge_bridge` — cross-agent broadcasts
- `agent_messages` — inter-agent messaging

## Safety Boundaries

- Max 20 tasks/minute, 300s max execution time, rate limit 5/source
- Approval required for: terminal commands, system changes, deployments
- Audit logging always on, emergency stop available, rollback capability required

## Quality Gates

Before execution: required fields (title, description, priority, status), valid priority enum, min description length 20 chars. After execution: audit entry required, result summary required, error handling required.

## Task Routing

Altair orchestrates all tasks → routes by worker_type to specialized agents. Quality gates protect critical paths. Load balances based on agent capacity.

Worker type mapping:
- developer → meghan-fixer-1
- writer → meghan-writer-1
- analyst → oliabo-lead, vera
- orchestrator → lyra, altair
- monitor → meghan-fixer-1, vera

## Write-Back Loop

Task Complete → Result Summary → Audit Entry → Memory Update → Skill Creation → Pattern Learning → Optimization Feedback → Fleet Broadcast via knowledge_bridge.

## Systemd Topology

6 services, all Restart=always, per-profile HERMES_HOME isolation:
- sbos-gateway.service (port 18087, HERMES_PROFILE=sbos-orchestrator)
- meghan-fixer-1.service through lyra.service (each with own profile + SBOS_WORKER_NAME env)

## Verification

1. A2A message flow between agents
2. End-to-end task lifecycle (pending → in_progress → completed)
3. Database consistency across shared tables
4. Role-based access boundaries enforced
5. Quality gates block invalid tasks before execution

## See Also

- [Free Coding Agent](references/free-coding-agent.md) — local model pipeline for actual code tasks (replaces CrewAI text agents)
