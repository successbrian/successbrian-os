# Verification-First Workflow — Reference

Sep 12 2026 session: email tracking was fully wired but unused.

## What happened

- `tracking_service.py` on :8090 — running, correct, handles `/o/{id}.gif` (open pixel) and `/c/{id}?url=` (click redirect)
- `outreach_sender.py` line 324 — `MIMEText(body, "plain")` — plain text, no pixel, no click-wrap
- Result: 1,132 emails sent, 0 opens, 0 clicks, 0 bounces, 0 replies

## Root cause

The sender sent plain-text emails. Plain text can't carry a tracking pixel (needs HTML `<img>`). Links weren't wrapped in the `/c/` redirect. `TRACKER_URL` was `http://127.0.0.1:8090` (localhost, unreachable from recipients).

## The fix: outreach_sender_tracked.py

Three changes, nothing else touched:
1. Plain text → `MIMEMultipart("alternative")` with both plain and HTML parts
2. Open pixel embedded: `<img src="{PUBLIC_URL}/o/{recipient_id}.gif" width="1" height="1" style="display:none"/>`
3. Links wrapped in click redirect: `{PUBLIC_URL}/c/{recipient_id}?url={original_url}` (URL-encoded)

## The handshake bug (found and fixed)

`track_sbos_send()` originally fired-and-forget — didn't return the `email_recipients.id` it created. The sender then used the `outreach.queue.id` as the pixel/redirect target — a DIFFERENT sequence from what the tracker updates. Fix: `track_sbos_send()` now returns `recipient_id` from the `/api/send` response, and the sender uses that ID for pixel and redirect.

## Verification (mock tracker, 5/5 pass)

- ✅ `track_sbos_send()` returns `recipient_id=777`
- ✅ Pixel points at `/o/777.gif`
- ✅ Links wrapped in `/c/777?url=`
- ✅ Original URL preserved in redirect target (URL-decoded)
- ✅ multipart/alternative structure
- ✅ Syntax OK, dry-run OK, no real sends risked

## Key principle

**Before assuming a tracking pipeline is broken, READ THE SENDER CODE — the infrastructure may exist but be disconnected from the send path.**
