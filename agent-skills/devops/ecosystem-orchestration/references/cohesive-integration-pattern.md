# Cohesive Integration System Pattern
# Deployed: Aug 8, 2026 — 9-VP all-hands huddle session

## When to use this pattern
When deploying a new system-wide capability that must reach all agents through all layers simultaneously.

## The Pattern: 6-Layer Integration

```
Layer 1: PostgreSQL (source of truth)
  → altair.issues, altair.event_log, altair.action_items, altair.brian_decisions
  → All operational state lives here. No markdown files for state.

Layer 2: SBOS Goals/Projects
  → Link altair.issues to public.goals and public.projects
  → Creates goal→project→task hierarchy Brian can track

Layer 3: Knowledge Bridge (targeted)
  → Send individual messages to EACH agent with THEIR specific issues
  → Don't just broadcast to 'all' — Meghan gets CEO review, Lyra gets monitoring trigger, etc.
  → urgency='important' for action-required, 'routine' for awareness

Layer 4: Agent Dreams (cross-agent memory)
  → Write dreams for each agent that needs to remember findings
  → agent_name, dream_type, summary, details

Layer 5: AnythingLLM (agent bulletin board)
  → Upload to workspace #8 (Agent Ecosystem)
  → API: http://localhost:3001/api/workspace/{slug}/upload
  → Auth: Bearer token (see anythingllm-upload-pattern.md)
  → Creates agent-accessible knowledge without DB access

Layer 6: /home/altair/config/ (code & policies)
  → CONNECTORS.md documents the architecture
  → Human-readable, git-trackable
  → NOT for operational state
```

## Implementation Checklist

1. Create altair.* schema tables if not exist (issues, event_log, action_items, brian_decisions)
2. Seed issues from huddle/powwow findings
3. Create SBOS goal + projects linked to issues
4. Send targeted KB messages to every affected agent (use their exact agent_name)
5. Write agent dreams for key agents
6. Upload summary to AnythingLLM workspace #8
7. Log all integration actions to altair.event_log
8. Write CONNECTORS.md to /home/altair/config/

## Pitfalls

- **Knowledge bridge column names:** `sender`, `target`, `subject`, `body`, `urgency` — NOT `source_agent`, `message_type`, `title`, `priority`
- **Agent dreams column names:** `agent_name`, `dream_type`, `summary`, `details` — NOT `agent`, `dream`
- **Goals column names:** `title`, NOT `name`. Projects: `title`, `lead_agent`, NOT `name`, `owner`
- **Group membership:** Adding user to group doesn't take effect until new login. Use `sudo` for /home/altair/ writes until session restart
- **AnythingLLM API key:** `491DN2G-KGR4WP8-NSET7BH-GX0V6VG` (from anythingllm-upload-pattern.md reference)
- **Files at /home/altair/ MUST be code/policy only** — Brian explicitly corrected writing operational state to markdown files (Aug 8, 2026)
