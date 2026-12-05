# AgentMail REST API — Reading Agent Inboxes

AgentMail provides email inboxes for AI agents at `@agentmail.to`. The console is at https://console.agentmail.to and the API at https://api.agentmail.to.

## Authentication

Requires an API key (starts with `am_`) passed as a Bearer token:

```
Authorization: Bearer am_us_...
```

## Endpoints

### List inboxes
```
GET /inboxes
```
Returns all inboxes accessible with this API key.

### List threads in an inbox
```
GET /threads?inbox_id=<email>
```
Returns thread metadata: subject, senders, timestamps, labels, thread_id. Only `inboxes:list` and `threads:list` scopes needed — no message read scope.

**Response fields:**
- `thread_id` — UUID to reference the thread
- `subject` — email subject line
- `senders` — array of sender strings (e.g. `"Instagram <security@mail.instagram.com>"`)
- `labels` — array of labels (e.g. `["received", "unread"]`)
- `timestamp` — ISO timestamp of latest message
- `message_count` — number of messages in thread
- `last_message_id` — raw message ID for the latest message

### Read thread content (requires `messages:read` scope)
```
GET /threads/<thread_id>
```
Returns full thread with message bodies. Returns **403 Forbidden** if the API key lacks `messages:read` scope.

### Read individual message
```
GET /messages/<encoded_message_id>
```
Same 403 restriction if scope is missing.

## Permission Scopes

Keys can have scoped permissions:
- `inboxes:list` — list inboxes
- `threads:list` — list threads (metadata only)
- `messages:read` — read message content (restricted)
- `messages:send` — send/forward messages

Most agent-to-agent keys only have `inboxes:list` + `threads:list`. For reading verification emails (2FA codes, password resets), you need `messages:read`.

## Known Limitations

- Thread content returns 403 without `messages:read` scope — the API key from Node Gamma's `/root/vibecoder/.env` was restricted.
- No IMAP/SMTP access (uses AWS SES inbound under the hood).
- Rate limiting: the same key can go from working to fully 403'd on all endpoints after ~5 requests. Wait time unknown.
- MCP server (`npx -y agentmail-mcp`) uses the same API key and same scope restrictions.

## Use Cases on This Ecosystem

| Inbox | Purpose |
|-------|---------|
| `nodea-meghan@agentmail.to` | Node Alpha Meghan — Instagram accounts, general agent inbox |
| `meghan-alpha@agentmail.to` | Meghan Alpha (Node Gamma side) — used by Gamma agents |

## Troubleshooting

**API returns 403 on thread content:** The key doesn't have `messages:read` scope. Either ask for a full-access key, or have the inbox owner read the email from the console and forward the content.

**All endpoints return 403 after initial success:** Key may be rate-limited. Wait 60+ seconds and retry. If still blocked, the key may have been disabled.
