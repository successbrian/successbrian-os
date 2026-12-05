# Ecosystem Maintenance as SBOS Goals (2026-09-01)

Librarian and other ecosystem-maintenance agents are not just background services — they are first-class SBOS work.

## Pattern

When an agent's output affects the whole fleet's knowledge hygiene, create a goal/project/task structure:

- Goal category: `ecosystem_maintenance` or `personal_income` (as appropriate)
- Project: specific hygiene rhythm (e.g., "Daily ecosystem librarian hygiene")
- Tasks: concrete daily/multi-daily checks with due dates and priorities
- Owner agent: the agent responsible (e.g., `librarian`, `altair`)

## Example: Librarian (2026-09-01)

- Goal: "Ecosystem Knowledge Management" — category `ecosystem_maintenance`
- Project: "Daily ecosystem librarian hygiene"
- Tasks: outbox sweep → AnythingLLM ingestion, orphan cleanup, workspace hygiene check, knowledge file review, DB size check
- Cadence: multi-daily, not just the 30-min operational heartbeat

## Key Distinction

The 30-min heartbeat remains operational sync. The SBOS layer adds curation/quality enforcement. Both exist; neither replaces the other.
