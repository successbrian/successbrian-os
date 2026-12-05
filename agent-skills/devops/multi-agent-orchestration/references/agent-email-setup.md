# AgentMail REST API — Email Verification & Agent-to-Agent Comms

AgentMail provides REST API email inboxes for AI agents. Used for:
- Account verification emails (Instagram, Twitter, etc.)
- 2FA codes
- Agent-to-agent communication via email
- Receiving service notifications

## API Key Location

On this machine: stored by Meghan Gamma on Node Gamma at `/root/vibecoder/.env`.
For Node Alpha inboxes, the API key is `am_us_...` (Gamma's key works because inboxes are in the same org).

## API Endpoints

Base URL: `https://api.agentmail.to`

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/inboxes` | GET | List all inboxes in the org |
| `/threads?inbox_id=<email>` | GET | List threads in an inbox |
| `/threads/<thread_id>` | GET | Get thread content (may 403 with limited API key) |
| `/messages/<message_id>` | GET | Get individual message (may 403) |

## Authentication

```
Authorization: Bearer am_us_<key>
Content-Type: application/json
```

## Common Operations

### List all inboxes
```python
import urllib.request, json
req = urllib.request.Request("https://api.agentmail.to/inboxes",
    headers={"Authorization": f"Bearer {api_key}"})
resp = urllib.request.urlopen(req, timeout=15)
inboxes = json.loads(resp.read())
```

### List threads in an inbox
```python
req = urllib.request.Request(
    f"https://api.agentmail.to/threads?inbox_id=inbox-name@agentmail.to",
    headers={"Authorization": f"Bearer {api_key}"})
resp = urllib.request.urlopen(req, timeout=15)
threads = json.loads(resp.read())
```

### Read thread content (may be restricted)
```python
req = urllib.request.Request(
    f"https://api.agentmail.to/threads/{thread_id}",
    headers={"Authorization": f"Bearer {api_key}"})
# May return 403 Forbidden if API key scope is read-limited
```

## Known Issues

- **Thread content read may 403**: The API key may have limited permissions (list only, no read body). Use the console at https://console.agentmail.to as fallback.
- **Inbox creation is not documented from API**: Seem to be created via console only.
- **Rate limits**: Not documented but standard (free tier: 3,000 emails/month).

## AgentMail Console

If the API can't read content, use the console:
1. Go to https://console.agentmail.to
2. Log in with the org credentials (managed by Meghan Gamma)
3. Navigate to the inbox
4. Read the email manually
