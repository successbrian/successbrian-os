# Sep 1 2026 — outreach_sender.py Missing person_id Column

## Symptom
`email_engagement.emails_sent_hour` = 0 (target 100) while `outreach.queue` had 4,500 pending rows.
Queue entries transitioned to `status='error'` with error text `'person_id'` after every send attempt.
Ever-sent count across all campaigns: 0.

## Root Cause
`outreach_sender.py` line 289 SELECT clause was missing the `person_id` column.

`sent_due()` later accesses `r["person_id"]` at line 339 for SBOS tracking, raising `KeyError` on every row.
The exception handler catches it, marks the row `status='error'`, and continues — 100% failure rate with no emails sent.

## Fix
Added `person_id` to the SELECT clause at line 289.

Note: `select_leads()` already inserted `person_id` correctly (line 242). The bug was isolated to `send_due()`.

## Verification
- `py_compile` syntax check: PASS
- Source grep confirms `SELECT id, person_id, email` at line 289: PASS
- `outreach.queue` has 870 pending rows with non-null `person_id` for campaign 3: PASS
- Ad-hoc RealDictCursor test: `row["person_id"]` returns value without KeyError: PASS
- Real-world send: 24 emails sent from campaign 3 after fix before batch halted

## General Pattern
When a DB-to-dict pipeline accesses columns by name, the SELECT clause MUST include every accessed column. A missing column causes 100% failure that looks like an SMTP/auth problem but is actually a schema mismatch.

## Related
- `production-reaction-engine` skill: Email Engagement Pipeline section documents the activation + daemon hierarchy
- `production-metrics-verification` skill: Pattern 6 (reaction loop), Pattern 15 (email metrics tuple bug)
