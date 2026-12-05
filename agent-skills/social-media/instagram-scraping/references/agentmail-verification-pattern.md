# AgentMail — Instagram Account Verification Pattern

When creating new Instagram accounts, Instagram sends a verification/"Reset your password" email to the registered email address. If that inbox is an AgentMail inbox, you need the AgentMail API key to read the verification code.

## Known Inboxes

| Inbox | Purpose |
|-------|---------|
| `nodea-meghan@agentmail.to` | Node Alpha Meghan's inbox. Has Instagram emails for nodeameghan and node0meghan accounts. |
| `meghan-alpha@agentmail.to` | Meghan Gamma's inbox (on Node Gamma). Separate AgentMail account. |

## Accessing the Inbox

### API Key

Stored in Meghan Gamma's `/root/vibecoder/.env` on Node Gamma:
```
AGENTMAIL_API_KEY="am_us_..."
AGENTMAIL_INBOX_ID="nodea-meghan@agentmail.to"
```

### REST API Endpoints

Base URL: `https://api.agentmail.to`
Auth: `Authorization: Bearer <api_key>` (Content-Type: application/json)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/inboxes` | GET | List all inboxes on the account |
| `/threads?inbox_id=<email>` | GET | List all threads in an inbox. Returns metadata (subject, senders, recipients, timestamps, labels). |
| `/threads/<thread_id>` | GET | Get thread details + message content (**may return 403** depending on API key scope) |

### Known Limitation (June 2026)

The API key from Meghan Gamma's setup has `inboxes:list` and `threads:list` scope but **NOT** `messages:read` scope. Calling the individual thread endpoint returns HTTP 403 Forbidden. Attempting to get a single message via `/inboxes/<email>/messages` also returns 403.

After a few rapid requests, even the list endpoints may return 403 due to rate limiting on the API key. Wait 30-60 seconds before retrying.

### Alternative: AgentMail Console

If the API can't read message bodies, the web console at https://console.agentmail.to is the fallback. It uses Clerk authentication. If you can't log in, ask the person who owns the account (usually Meghan Gamma) to read the email and forward the content.

### Alternative: Gmail Vault Forwarding

If emails are forwarded to `successbrian.vault@gmail.com`, they can be read via IMAP:
- Host: imap.gmail.com:993 (SSL)
- User: successbrian.vault@gmail.com
- App password: rzwmhyedsmgqoyrg
- Search: `mail.instagram.com` in `[Gmail]/All Mail`

## What to Look For

Instagram's verification email has subject: **"Reset your password"** from `security@mail.instagrammail.com`. It contains either:
- A 6-digit confirmation code
- A password reset link to confirm the account

Once confirmed, the account (`node0meghan@...`) can log in with the password `bL$23239094!1971` (or the temp password from the email).
