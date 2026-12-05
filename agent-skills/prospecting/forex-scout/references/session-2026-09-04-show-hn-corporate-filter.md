# Show HN Run — Corporate Email Filter Gap (Sep 4, 2026)

## Issue
Show HN search for `Show HN: quantitative` returned the `tf-quant-finance` repo (TensorFlow Quant Finance library). Committers were Google employees with `@google.com` emails:
- Juan Perez (perezju@google.com)
- Russell Power (power@google.com)
- Alex Lembcke (alex.lembcke@gmail.com) — this one is actually personal gmail
- Cyril Chimisov (cyrilchimisov@google.com)
- Matej Rizman (matejr@google.com)
- Ashish Saxena (saxeas@google.com)
- Jack Gillett (jack.gillett@cantab.net) — **legitimate** (Cambridge alumni)
- Viktoria Csizmadia (viktoriac@google.com)
- Pavel Shmakov (pshmakov@google.com)

Of 10 inserted prospects, 6 were corporate @google.com emails. These are NOT individual forex traders — they're Google engineers working on a quant finance library.

## Root Cause
JUNK_EMAIL_PATTERNS in forex_scout_v4.py did not include `@google\.com` as a corporate domain to reject.

## Fix Applied
Added `r'@google\.com'` to JUNK_EMAIL_PATTERNS in forex_scout_v4.py.

## Additional Gap: Single-Character Last Names
The prospect "Adam S" (adamsohn_1@hotmail.com) was inserted with last_name = "S" (single character). The name inference from email local-part `adamsohn_1` split on underscore gave parts `['adamsohn', '1']` — the '1' was filtered by digit check, but the name inference from git author name "Adam S" (or similar) produced single-char last name.

**Fix needed in infer_name():** Reject any inferred last_name with length < 2.

## Verification
Run `scripts/verify_core_logic.py` after edit to confirm:
- `is_junk_email("test@google.com") == True`
- `infer_name("Adam S", "adamsohn_1")` returns (None, None) for single-char last name

## Files Updated
- `scripts/forex_scout_v4.py` — JUNK_EMAIL_PATTERNS + infer_name() single-char last name guard