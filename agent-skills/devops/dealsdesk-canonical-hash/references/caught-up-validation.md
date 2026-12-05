# Caught-up Validation Patterns for DealsDesk Canonical Hash

## Background

When `backfill.py` runs in a caught-up state (0 listings processed, all listings already indexed), it appends an entry to `backfill_run_summary.log` with a specific format. Validation of this entry relies on a strict regex that must account for subtle formatting details that commonly cause failures.

## Critical Gotchas

### 1. Em Dash (U+2014) vs Hyphen-Minus

**The entry uses an em dash (`—`, U+2014) between "caught up" and the count:**

```bash
System caught up — 0 unindexed of 40497 total
```

**MUST NOT be replaced with:**

```bash
System caught up - 0 unindexed of 40497 total
```

**Impact:** Regex patterns missing the em dash will reject syntactically correct entries.

### 2. Pipe Character in parsed_at Field

The `parsed_at` field uses `0|NULL`. In a bash regex character class, the pipe must be escaped or bracketed:

```bash
# Correct (escaped)
pattern='... parsed_at\ 0[|]NULL'

# Correct (bracketed)
pattern='... parsed_at\ [0-9]+\|[A-Z]+'

# WRONG (unescaped)
pattern='... parsed_at\ 0|NULL'   # '|' becomes alternation operator
```

### 3. Timestamp Precision

The timestamp uses `%H:%M:%S` (single S). Common mistake:

```bash
# WRONG: double-S in pattern
ts='2026-09-11 10:08:SS CDT'

# CORRECT: single-S
ts='2026-09-11 10:08:57 CDT'
```

**Why:** `%H:%M:SS` in `date` command produces `10:08:SS CDT` which is an invalid timestamp.

### 4. Validation Workflow

When validating caught-up entries:

```bash
ts=$(TZ=America/Chicago date '+%Y-%m-%d %H:%M:%S %Z')
if [[ -z "$ts" || ! "$ts" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}\ [A-Z]{2,5}$ ]]; then
  printf 'Refusing to append: invalid timestamp: %q\n' "$ts" >&2
  exit 1
fi

entry="$ts - Backfill complete. 0 listings processed. Exit code 0. System caught up — 0 unindexed of 40497 total. DB verity: 0 unindexed, parsed_at 0|NULL (caught-up state, expected)."

pattern='^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}\ [A-Z]{2,5}\ -\ Backfill\ complete\.\ 0\ listings\ processed\.\ Exit\ code\ 0\.\ System\ caught\ up\ —\ 0\ unindexed\ of\ 40497\ total\.\ DB\ verity:\ 0\ unindexed,\ parsed_at\ 0[|]NULL\ '

if [[ ! "$entry" =~ $pattern ]]; then
  printf 'Refusing to append: invalid summary entry: %q\n' "$entry" >&2
  exit 1
fi
```

**Key points:**
- Timestamp validation prevents empty or malformed timestamps
- Regex must escape pipe `\|` and include em dash `—`
- Date format `%H:%M:%S` ensures proper 24-hour clock representation

### 5. File Format Verification

Always check the raw file bytes, not display-only line numbers:

```bash
# Correct: using raw bytes
python3 - <<'PY'
from pathlib import Path
b = Path('backfill_run_summary.log').read_bytes()
print('trailing_newline=', b.endswith(b'\n'))
print('last_byte_hex=', b[-1:].hex() if b else 'empty')
PY

# WRONG: using read_file (adds line number prefixes)
# read_file shows N|YYYY-MM-DD... but that's display-only, not file content
```

## Practical Examples

### Valid Caught-up Entry

```
2026-09-11 10:09:08 CDT - Backfill complete. 0 listings processed. Exit code 0. System caught up — 0 unindexed of 40497 total. DB verity: 0 unindexed, parsed_at 0|NULL (caught-up state, expected).
```

### Invalid (would fail validation)

```
2026-09-11 10:08:SS CDT - Backfill complete. 0 listings processed. Exit code 0. System caught up - 0 unindexed of 40497 total. DB verity: 0 unindexed, parsed_at 0|NULL (caught-up state, expected).
```

**Failure reasons:** invalid timestamp AND hyphen instead of em dash.

## Debugging Tips

1. **Check timestamp command:** Ensure `date '+%Y-%m-%d %H:%M:%S %Z'` produces valid format in your environment
2. **Em dash copy-paste:** Use the actual em dash character, not keyboard hyphen
3. **Pipe escaping:** In regex character classes, use `\|` or `[|]` to match literal pipe
4. **File byte validation:** Use `xxd` or Python raw bytes to verify file content after appending

## Integration

This reference is used by:
- The `dealsdesk-canonical-hash` skill's append-entry validation code
- Manual run verification scripts
- Future skill implementations that need to validate caught-up entries

**Last updated:** 2026-09-11