# Agent Email Alert Pattern — AgentMail.to + Separate Inboxes

## Rule: Every Agent Gets Their Own Inbox
Never share email inboxes between agents. Brian explicitly rejected this Aug 8, 2026: "nobody's scripts should use meghan's email. hell no."

## Setup Pattern

1. Each agent gets their own AgentMail.to inbox (e.g., `altair@agentmail.to`)
2. API key scoped to the agent's organization
3. Send via `POST https://api.agentmail.to/v0/inboxes/{inbox_id}/messages/send`
4. **Critical AgentMail field name:** use `text` for body, NOT `body` — using `body` sends blank emails

## Email Alert Script Template

```python
import requests, os
API_KEY = os.environ.get("AGENTMAIL_API_KEY")
INBOX_ID = "agent-name@agentmail.to"  # THIS agent's inbox only
BRIAN_EMAIL = "brian.lathe@outlook.com"

def send_alert(subject, body, priority="info"):
    prefix = {"critical": "🔴", "warning": "⚠️", "info": "ℹ️"}.get(priority, "ℹ️")
    payload = {
        "to": [BRIAN_EMAIL],
        "subject": f"{prefix} [AgentName] {subject}",
        "text": body,  # NOT "body" — AgentMail requirement
    }
    resp = requests.post(
        f"https://api.agentmail.to/v0/inboxes/{INBOX_ID}/messages/send",
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        json=payload, timeout=30
    )
    return resp.status_code == 200
```

## Production Alert Template
Send when a component stops producing within 2-hour SLA:
```
ECOSYSTEM ALERT — {stream}
METRIC: {metric}
CURRENT VALUE: {value}
THRESHOLD: {threshold}
TIME: {timestamp}
```

## Existing Inboxes (Do NOT Cross-Use)
| Inbox | Owner | Status |
|-------|-------|--------|
| `nodea-meghan@agentmail.to` | Meghan | Active — DO NOT USE |
| `nodeg-meghan@agentmail.to` | Gamma | Kill target — separate org |
| `TBD` | Altair | Not yet created (I-016) |

## Pitfalls
- AgentMail API key may be scoped to one organization — can't create inboxes in other orgs
- Brian's Outlook has bounced on AgentMail in the past — may need Gmail SMTP fallback
- `successbrian.vault@gmail.com` has 500 sends/day limit — don't use for agent alerts
