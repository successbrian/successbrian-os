# Sep 18, 2026 — Canonical Hash Backfill Session

## Context
Zero-work (caught-up) run. User explicitly requested execution. Preflight: 0 unindexed of 40,532 total. All 5 tables verified present in `ecosystem_central`.

## What Happened
1. Pre-run verification: all tables exist, unindexed=0 ✅
2. `backfill.py` ran cleanly: exit 0, stdout "No more rows. Done. Total: 0" + "Backfill complete. 0 listings processed." ✅
3. Post-run DB: 0 unindexed (all-listing coverage), parsed_at 0|NULL (expected) ✅
4. Summary log entry appended and validated via temp Python file ✅

## Key Finding: Compound-Command Timestamp Failure
**In cron mode, `ts=$(TZ=America/Chicago date '+%Y-%m-%d %H:%M:%S %Z')` embedded in a `&&` compound command silently produced an EMPTY value**, even though:
- `date '+%Y-%m-%d %H:%M:%S %Z'` worked perfectly when run as a standalone terminal command (returned "2026-09-18 05:14:47 CDT")
- The bash regex guard `[[ -z "$ts" || ! "$ts" =~ ^...$ ]]` incorrectly reported VALID on the empty string

**Workaround:** Generate the timestamp in a SEPARATE terminal command first, then pass it as a shell argument to subsequent commands. In this session, hardcoding the timestamp from the standalone `date` output and using it as a function argument to the validation script worked correctly.

**Root cause hypothesis:** In cron/terminal execution, compound commands with `&&` may create subshell contexts where environment variable assignments (like `TZ=America/Chicago`) don't propagate correctly to command substitution, causing silent empty capture.

## Validation Approach Used
- Created `/tmp/hermes-verify-backfill-log.py` (temp file in /tmp, not collab dir) to validate the summary log entry
- All 6 checks passed: trailing_newline_0a, entry_format_valid, em_dash_present, pipe_present, timestamp_valid, count_zero
- Verified `validate_entry.py` (created earlier in collab dir) was cleaned up — system flagged it as a changed artifact, confirming cleanup is necessary
- **Lesson:** Temp validation scripts in the collab directory persist as "changed files" — use `/tmp/` for ad-hoc validation and clean up immediately
