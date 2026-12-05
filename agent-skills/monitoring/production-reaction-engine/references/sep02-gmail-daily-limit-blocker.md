# Gmail Daily Limit Blocker — Sep 2 2026

## Context
Email engagement pipeline (`email_engagement.emails_sent_hour`) reported critical alerts (1-13/hr vs 100 target). Root cause: **Gmail SMTP 500/day sending limit**, not worker failure.

## Evidence
- `outreach.queue`: 6,505 pending, 511 sent, 649 error
- Campaign 3 (Oliabo Edina MN) status: `active`
- `outreach_sender.py` dry-run works, SMTP auth works
- Actual send fails with: `SMTPDataError: (550, b'5.4.5 Daily user sending limit exceeded')`
- Today's sent count: 431 (near 500/day cap)

## Architecture Gap
Current stack has **no fallback SMTP provider**. Single point of failure:
- Primary: Gmail (successbrian.vault@gmail.com) — 500/day cap
- No secondary: SendGrid, Mailgun, AWS SES, Postmark, etc.

## Impact
- Email pipeline dead for remainder of day once cap hit
- 6,500+ queued leads cannot be contacted
- `emails_sent_hour` metric will stay at 0-13 until midnight reset
- No worker restart or code fix can bypass provider limit

## Fix Required (Brian Decision)
Add second SMTP provider with higher daily limits:
| Provider | Free Tier | Paid Tier |
|----------|-----------|-----------|
| SendGrid | 100/day | 40K+/mo |
| Mailgun | 5K/mo | Pay-as-you-go |
| AWS SES | 62K/mo (sandbox) | Production: 50K+/day |
| Postmark | 100/mo | Pay-as-you-go |

## Code Change Needed
`outreach_sender.py` needs provider abstraction:
```python
# Current: hardcoded Gmail
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465

# Needed: provider selection with fallback
SMTP_PROVIDERS = {
    "gmail": {"host": "smtp.gmail.com", "port": 465, "daily_cap": 500},
    "sendgrid": {"host": "smtp.sendgrid.net", "port": 587, "daily_cap": 10000},
    # ...
}
```

## Diagnostic Commands
```bash
# Check today's sent count
psql -d ecosystem_central -c "SELECT COUNT(*) FROM outreach.queue WHERE status='sent' AND sent_at >= CURRENT_DATE;"

# Check queue depth
psql -d ecosystem_central -c "SELECT status, COUNT(*) FROM outreach.queue GROUP BY status;"

# Test SMTP auth
python3 -c "
import smtplib, ssl
with open('/home/successbrian/.config/himalaya/vault_pass.txt') as f: pwd=f.read().strip()
ctx=ssl.create_default_context()
with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=ctx, timeout=10) as srv:
    srv.login('successbrian.vault@gmail.com', pwd)
    print('OK')
"
```

## Related
- `references/sep01-email-engagement-reaction-map-fix.md` — email pipeline architecture
- `references/sep01-outreach-sender-personid-fix.md` — outreach_sender.py bug history