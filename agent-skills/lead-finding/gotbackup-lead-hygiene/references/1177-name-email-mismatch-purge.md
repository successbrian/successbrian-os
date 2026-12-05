# Cycle #1177 Hygiene Action — Name/Email Mismatch Purge

## Trigger
Post-cycle verification revealed 1 bad lead in file: `Brent Grayson (ID 240499065) → guyla@totalcabinetsinc.com` — no name fragments in email.

## Root Cause
Cycle script lacked `name_email_match()` validation. The bad lead entered during second run of Cycle #1177 (double-run incident).

## Action Taken
1. Removed lead line + blank line from `leads-found.md` (line 417)
2. Updated header: `10 NEW → 9 NEW`, `212 TOTAL → 211 TOTAL`
3. Updated footer: same changes
4. Removed ID 240499065 from `existing_ids.txt` (212 → 211 lines)
5. Verification PASSED: 211 unique IDs, counts consistent

## Prevention
- `name_email_match()` now wired into cycle script filtering loop (see `gotbackup-heartbeat-cycle/references/name-email-matching-validation.md`)
- Future bad name/email matches will be caught at ingestion, not post-hoc

## Related
- Double-run incident allowed this lead to enter: see `gotbackup-heartbeat-cycle/references/double-run-detection.md`
- Pre-run output showed 4 additional bad leads that were NOT in file (caught by first run's blocklist update): Ivan Olvera, Kenneth Glenn, Rondal Lee, Ronald Richburg