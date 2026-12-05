# Email Boundary Rules
# Established Aug 8, 2026

## The Rule

**Nobody touches Meghan's inbox.** `nodea-meghan@agentmail.to` is Meghan's email. Period. No agent sends from it, reads from it, or configures anything to use it without Brian's explicit direction.

## Email Ownership

| Inbox | Owner | Status |
|-------|-------|--------|
| `nodea-meghan@agentmail.to` | Meghan | Active — do not touch |
| `nodeg-meghan@agentmail.to` | Gamma | Kill target — separate AgentMail org |
| `altair@agentmail.to` | Altair | TBD — Brian creates when ready (I-016) |
| `altair.successbrian@gmail.com` | Altair | Alternative — 500 sends/day, dedicated |
| `successbrian.vault@gmail.com` | Vault | 500 sends/day max — do NOT use for agent alerts |

## Alert Delivery Until I-016 Is Resolved

Altair's email alert script exists at `/home/successbrian/altair/scripts/email_alert.py` with INBOX_ID="TBD". It will not send until Brian sets up an inbox. In the meantime, all alerts go through:
- Knowledge bridge (fleet-wide visibility)
- A2A hub (agent-to-agent)
- CLI session (direct to Brian when connected)
- Telegram bridge (if/when successbrian-svc is working)

## Pitfall

The script was initially configured with Meghan's inbox. Brian's response: "nobody's scripts should use meghan's email. hell no." This was immediately corrected. Do not repeat.
