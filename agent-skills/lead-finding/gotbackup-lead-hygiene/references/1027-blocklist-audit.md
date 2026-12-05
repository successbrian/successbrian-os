# Cycle #1027 Blocklist Audit Findings

## What Happened
Cycle #1027 ran clean: 10 found, 10 verified, 10 applied. Header/footer counts matched. But a manual audit discovered 3 REMOVE_IDS still present in `leads-found.md`:

- `1107093` — Monica Cortez (`monicamares@msn.com`) — unified_agents|ca_dre_roster name/email mismatch
- `240494383` — Julissa Gomez (`JULISSA_SBONE@YAHOO.COM`) — cslb_contractors partial mismatch
- `240494382` — Pablo Rosas (`prosas@trb.bank`) — cslb_contractors bank corporate domain

These IDs were already in the cycle script’s `REMOVE_IDS` set (added in prior cycles), but the script’s rebuild loop did not purge them because they were already deployed in the file from earlier cycles. The script only filters rows it encounters during its own run — it does not retroactively scan the full file for stale blocklist entries.

## Root Cause
The rebuild logic in `cycleNNN_find_apply.py` only filters rows encountered during the current run. If `REMOVE_IDS` is updated after a cycle has already written those rows, they persist until the next cycle rebuild happens to encounter them.

## Remediation Applied
1. Manually stripped the 3 rows from `leads-found.md`
2. Updated header/footer counts: 2642 → 2638 total, 10 → 8 new
3. Re-synced `existing_ids.txt`
4. Added `231363538` (Emma Lopez household email mismatch) to the cycle #1027 blocklist
5. Verified: 2638 unique IDs, counts match, no REMOVE_IDs remain

## Lesson
Always audit for stale REMOVE_IDS after any cycle that modifies blocklists. The script’s blocklist is a forward-looking filter, not a retroactive purge. A separate hygiene pass is required to clean already-deployed junk.
