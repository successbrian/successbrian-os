# A2A Message Triage & Filter Layer — Origin

**Established:** Jul 21, 2026 — Brian's session with Altair
**Updated:** Jul 21, 2026 — Single Telegram token, Lyra added to council, Router Agent planned
**Source conversation:** Brian described the architecture shift directly. Key quotes:

> "You should be reading all traffic. Meghan should be reading all traffic. Mavity should be reading all traffic."

> "Intercept what isn't needed to go to me before it goes to me (from other agents)."

> "Fix things that agents report is broken."

> "Only pass to me what can't be fixed or actual Brian needed blockers."

## The Correction from Prior Model

Before Jul 21, Brian was the default message router. Agents sent him things and he triaged. The new model inverts this: **agents triage each other's messages; Brian is the final escalation path only.**

## The Triage Council

**Members (all see all traffic):**
- **Altair** — Infrastructure VP. Fixes broken services, configs, pipelines. Restarts gateways. Patches scripts.
- **Meghan** — CEO. Evaluates business impact. Routes revenue-relevant messages. Decides what needs Brian.
- **Mavity** — Node Zero watchdog. Detects node-level failures. SSH-restart. Cross-machine health.

**What they do with every message:** Fix → escalate only if stuck. No message reaches Brian until at least one triage agent has tried to resolve it.

## Implication for All Agent Work

Every time an agent considers sending something to Brian, it should first ask:

- Does this need Brian's unique authority (budget, credentials, business decision)?
- Could another agent (Altair, Meghan, Mavity) fix this instead?
- Is this routine coordination between agents that Brian doesn't need to see?

If the answer to the last two is yes — DON'T SEND TO BRIAN. Send to the triage council instead.

## What Still Needs Brian

From Brian's own words, things that MUST reach him:
- Actual blockers that can't be fixed
- Decisions he needs to make (budget, strategy, policy)
- Things that went through attempted fix and failed

## Agent Rollup: Wiring Incomplete (In Progress, Jul 21)

Brian's instruction: DealsDesk, real-estate-lead, and oliabo-lead all need to be routed into the A2A hub and sending regular updates.

**Current state per agent:**

| Agent | A2A Connected? | Status | Action Needed |
|-------|---------------|--------|---------------|
| **DealsDesk** | ✅ Has A2A env vars (`A2A_HUB_URL`, `A2A_ROLE`) in systemd drop-in | Running via systemd service. Has env vars configured but may not be publishing regular updates through hub. | Verify it's actually publishing; add regular status update cron |
| **Real-Estate-Lead** | ✅ A2A-enabled via AGENTS.md — registered at hub | Runs as Hermes profile. Has SOUL/USER/MEMORY/AGENTS files. Needs a gateway service to maintain A2A presence. | Create systemd service for its Hermes gateway |
| **Oliabo-Lead** | ❌ Not connected | Runs as standalone Hermes gateway (`hermes-gateway-oliabo-lead.service`) with its own HERMES_HOME. No A2A hub config. | Add A2A hub registration to gateway or add a dedicated A2A bridge |

**Wiring plan:**
1. DealsDesk: Verify existing env vars → test message send → add scheduled status pushes
2. Real-Estate-Lead: Create `hermes-gateway-real-estate-lead.service` systemd unit → register on hub → add status reporting
3. Oliabo-Lead: Add `A2A_HOST`/`A2A_HUB_URL` env vars or add A2A bridge script → register on hub
4. All three: Define status update format and cadence (recommended: every 4 hours at the existing Altair-Mavity check-in points)
