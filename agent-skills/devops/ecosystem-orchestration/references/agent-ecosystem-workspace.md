# Agent Ecosystem — Central War Room Workspace

**Chosen:** `agent-ecosystem` (AnythingLLM slug)
**Status:** Active (Jul 2026)
**Documents:** 3 (agent ecosystem overviews)

## Why This Workspace

On Jul 13, 2026, Brian specified that all agents need one central place in AnythingLLM for "hot news of what is changing." The `agent-ecosystem` workspace was chosen over other candidates because:

- Already contains ecosystem-level overviews (3 docs pre-existing)
- Covers the full multi-agent system — not scoped to a single product or niche
- Universal scope: hardware changes, agent additions, cron fixes, architecture decisions
- All agents (Altair, Meghan, DealsDesk, Mavity, Lyra) can read and write to it

## What Goes Here

- **Architecture changes** — new nodes, new agents, service migrations
- **Hot news** — what's broken, what's fixed, what's being built
- **Cross-machine state** — Alpha ↔ Node Zero coordination notes
- **Decision records** — why a particular architecture choice was made
- **Incident reports** — cron freezes, gateway crashes, recovery steps

## What Does NOT Go Here

- Per-product docs (CryptoStreemz, ContactFlowCRM, etc.) — those have their own workspaces
- Pipeline/lead data — that's in PostgreSQL
- Session logs — those go to daily memory files

## Workspace Directory Structure

All 10 workspaces as of Jul 2026:

| Workspace | Slug | Docs | Purpose |
|-----------|------|------|---------|
| Agent Ecosystem | agent-ecosystem | 3 | Central war room (THIS ONE) |
| Real Estate | real-estate | 4 | Mobile homes, tax liens |
| CryptoStreemz | cryptostreemz | 2 | Crypto product |
| ContactFlowCRM | contactflowcrm | 2 | CRM product |
| People Pipeline | people-pipeline | 2 | Lead enrichment |
| GotBackup | gotbackup | 2 | Backup product |
| Content & SEO | content-seo | 2 | Blog network |
| DealsDesk | dealsdesk | 2 | Grading engine |
| Hardware Fleet | hardware-fleet | 2 | Physical hardware inventory |
| Personal Finance | personal-finance | 2 | Brian's finances |

## How Agents Use It

Agents should push updates to this workspace after significant events:
- Cron scheduler fix documented here (Jul 13: missing job IDs, freeze recovery)
- Mavity partnership and check-in schedule
- New data sources or API integrations
- Architecture decisions (node additions, service migrations)

Pull (read) from this workspace at the start of every shift/briefing to catch up on changes since last session.
