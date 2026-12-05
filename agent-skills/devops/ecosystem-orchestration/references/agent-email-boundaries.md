# Agent Email Boundaries — No Shared Inboxes
# Established: Aug 8, 2026 — Brian corrected Altair on Meghan's email

## The Rule

**No agent ever uses another agent's email inbox. Period.**

Each agent gets its own email identity. Meghan's inbox (`nodea-meghan@agentmail.to`) is Meghan's alone. Gamma's inbox (`nodeg-meghan@agentmail.to`) is Gamma's alone. Nobody crosses these boundaries.

## What Happened

Altair's email alert script was initially configured to send from `nodea-meghan@agentmail.to` (Meghan's inbox). Brian's response: "nobody's scripts should use meghan's email. hell no."

Fixed: Script now uses TBD placeholder until Altair's own inbox is created (I-016).

## Correct Pattern

```python
# WRONG — never do this
INBOX_ID = "nodea-meghan@agentmail.to"  # Meghan's inbox

# RIGHT — each agent has their own
INBOX_ID = "TBD"  # Altair's inbox — set when Brian creates it
```

## Agent Email Assignments

| Agent | Email | Status |
|-------|-------|--------|
| Meghan | nodea-meghan@agentmail.to | Active — DO NOT USE |
| Gamma | nodeg-meghan@agentmail.to | To be killed (I-017) |
| Altair | TBD | I-016 — pending Brian setup |
| OneTrade | TBD | Future |
| Sports Betting Agent | TBD | Future |

## Audit Pattern

Before deploying any script that sends email: `grep -r "agentmail\|@agentmail.to" <script>` and verify the inbox belongs to the correct agent.
