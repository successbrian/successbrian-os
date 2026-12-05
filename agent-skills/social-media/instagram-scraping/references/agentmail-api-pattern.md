# AgentMail REST API — Reading Agent Inboxes Programmatically

AgentMail (agentmail.to) provides email inboxes for AI agents. It has a REST API and an MCP server (`agentmail-mcp`).

## REST API Endpoints

Base URL: `https://api.agentmail.to`
Auth: `Authorization: Bearer <api_key>` (key starts with `am_`)

### List Inboxes
```
GET /inboxes
Response: {"count": N, "inboxes": [{"inbox_id": "...", "email": "...", "display_name": "..."}]}
```

### List Threads in an Inbox
```
GET /threads?inbox_id=<email>
Response: {"count": N, "threads": [{"thread_id": "...", "subject": "...", "senders": [...], "recipients": [...], "timestamp": "...", "labels": ["received", "unread"]}]}
```

### Read Thread Content
```
GET /threads/<thread_id>  (may also need ?inbox_id=<email>)
Response: 403 Forbidden if API key only has list scope
```

### Send Message
```
POST /messages/send
Body: {"inbox_id": "...", "to": [...], "subject": "...", "text": "..."}
Response: 404 Not Found if key lacks send scope
```

## Permission Scopes

The API key from Meghan Gamma's `/root/vibecoder/.env` (`am_us_inbox_...`) has:
- `inboxes:list` — ✅ Works
- `threads:list` — ✅ Works (returns subjects, senders, timestamps)
- `threads:read` — ❌ Returns 403 (cannot read email body/attachments)
- `messages:send` — ❌ Returns 404

This means the key can **discover** emails exist but cannot **read** their content. To read email bodies, either:
1. Use the AgentMail web console at https://console.agentmail.to (Clerk auth)
2. Get a full-access API key
3. Forward the email to a different service (Gmail vault) that has IMAP access

## MCP Server

The `agentmail-mcp` npm package provides MCP tools:
- `list_inboxes`, `get_inbox`, `create_inbox`, `delete_inbox`
- `list_threads`, `get_thread`
- `send_message`, `reply_to_message`, `forward_message`
- `update_message`, `get_attachment`

Configure in `~/.hermes/config.yaml`:
```yaml
mcp_servers:
  agentmail:
    command: "npx"
    args: ["-y", "agentmail-mcp"]
    env:
      AGENTMAIL_API_KEY: "am_..."
```

## Key Finding (June 2026)

The `nodea-meghan@agentmail.to` inbox exists and receives Instagram emails (security@mail.instagram.com). Two emails were found:
1. "New login to Instagram from 6T Dev" — June 9 (nodeameghan login alert)
2. "Reset your password" — June 12 (node0meghan account confirmation)

The email body could not be read with the available API key scope.

## AgentMail Console

The console at https://console.agentmail.to uses Clerk authentication (`pk_live_Y2xlcmsuY29uc29sZS5hZ2VudG1haWwudG8k`). It's a Next.js app with OAuth/SSO login. The login page redirects to `/sign-up` if not authenticated. The console can access inbox email bodies that the REST API key cannot.
