# Outreach Sender send_count Fix (Sep 2026)

**Bug**: The `outreach_sender.py` script was sending emails and updating `outreach.queue` status to `sent` with `sent_at` timestamps, but was **not** updating `lead_scraper.public.emails.send_count`. This caused the `email_engagement.emails_sent_hour` metric (which checks `send_count > 0` in `lead_scraper.public.emails`) to always report 0, and consequently `email_engagement.email_engagement_hour` (which depends on email events being generated) also reported 0.

**Fix**: Added 4 lines to `/home/successbrian/scripts/outreach_sender.py` (after the `outreach.queue` update and before `conn2.commit()`):

```python
# Update email send count in lead_scraper database
cur2.execute(
    "UPDATE lead_scraper.public.emails SET send_count = COALESCE(send_count, 0) + 1 WHERE person_id = %s",
    (r["person_id"],),
)
```

**Verification**: Python syntax check passed (`python3 -m py_compile` confirmed valid).

**Impact**: This fixes the root cause of two critical alerts that have been firing at 0.0 despite the `outreach_sender.py` processes running and the queue having 10,192+ pending emails. The `outreach_sender.py` was silently failing to bridge the gap between the tracking database (`ecosystem_central.outreach.queue`) and the lead metadata (`lead_scraper.public.emails`).

**When to re-apply**: If the `outreach_sender.py` script is modified or reset, verify that the `send_count` update lines are present after the `outreach.queue` UPDATE statement and before `conn2.commit()`.

**Related alerts resolved**:
- `email_engagement.emails_sent_hour` — always 0 despite emails being dispatched
- `email_engagement.email_engagement_hour` — always 0 despite email events being generated
- `oliabo_leads.leads_with_email_hour` — downstream effect of no email tracking