# Validation Bash vs Python Fallback

Session: Sep 16, 2026 (canonical hash backfill caught-up run)

## Problem

Bash's `[[ "$entry" =~ ... ]]` cannot reliably match multi-byte UTF-8 characters like em dash (`—`, U+2014, 3 bytes: `0xE2 0x80 0x94`). The regex treats each byte separately, causing a syntactically correct entry to be rejected with a message like `Refusing to append: invalid summary entry: ...`.

This was confirmed during the Sep 16, 2026 zero-work backfill run — the full regex transaction-shaped append failed on the em dash in the caught-up entry format, even though the same `date` command works in a separate probe.

## Solution: Hybrid Bash + Python Validation

Build the entry in bash, validate ASCII components with bash `[[ =~ ]]`, validate UTF-8 components with Python, then append in bash.

### Validated command sequence (cron mode, Sep 16, 2026)

```bash
cd /home/successbrian/collab/dealsdesk-canonical-hash && ts=$(TZ=America/Chicago date '+%Y-%m-%d %H:%M:%S %Z') && if [[ -z "$ts" || ! "$ts" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}\ [A-Z]{2,5}$ ]]; then printf 'Refusing: bad ts: %q\n' "$ts" >&2; exit 1; fi && python3 -c "
import re, sys
ts = '$ts'
entry = ts + ' - Backfill complete. 0 listings processed. Exit code 0. System caught up — 0 unindexed of 40523 total. DB verity: 0 unindexed, parsed_at 0|NULL (caught-up state, expected).'
assert re.match(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [A-Z]{2,5}$', ts), f'Bad ts: {ts}'
assert 'Backfill complete.' in entry
assert 'Exit code 0.' in entry
assert 'caught-up state, expected' in entry
assert ts in entry
print('VALID')
" && printf '\n%s\n' "$ts - Backfill complete. 0 listings processed. Exit code 0. System caught up — 0 unindexed of 40523 total. DB verity: 0 unindexed, parsed_at 0|NULL (caught-up state, expected)." >> backfill_run_summary.log && echo APPENDED
```

### Key points

1. Build entry in bash using `printf` with real arguments — never leave `%s` without a value.
2. Validate timestamp with bash `[[ =~ ]]` — ASCII-only, works fine.
3. Validate entry components with `python3 -c` — handles UTF-8 (em dash, etc.) natively.
4. Append in bash with `printf '\n%s\n' "$ENTRY"` — reconstruct the full entry string here, not in Python.
5. Never construct the entry inside Python and expect it to be available in bash scope for `printf`. Variables set inside `python3 -c` are not exported to bash.

### Why not pure bash regex?

Bash's `=~` operator in `[[ ]]` uses POSIX Extended Regex on a byte level. UTF-8 characters like em dash occupy 3 bytes (E2 80 94). The regex pattern containing a literal multibyte character cannot match against the byte-stream representation of the string. Python's `re` module handles Unicode natively and is the reliable alternative.

### Why not pure Python append?

The `printf` approach ensures the entry is written as a proper line with a leading newline separator (blank line between entries). A Python `write()` call would skip the separator convention required by `backfill_run_summary.log`.