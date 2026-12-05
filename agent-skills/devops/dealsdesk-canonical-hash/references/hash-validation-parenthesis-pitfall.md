# Parenthetical Text in Entry Regex — Pitfall (Sep 19, 2026)

## Problem

The caught-up entry format wraps "caught-up state, expected" in parentheses:

```
(caught-up state, expected).
```

When building a Python regex targeting this phrase, a pattern like
`caught-up state, expected\.` **silently fails** because the closing `)`
sits between `expected` and the terminal `.`.

## Diagnosis

```python
import re
entry = "2026-09-19 05:42:52 CDT - Backfill complete. 0 listings processed. Exit code 0. System caught up — 0 unindexed of 40540 total. DB verity: 0 unindexed, parsed_at 0|NULL (caught-up state, expected)."

# WRONG — fails, the ) is between expected and .
re.search(r"caught-up state, expected\.", entry)    # no match

# CORRECT — include \) before \.
re.search(r"caught-up state, expected\)\.", entry)  # match
```

This is NOT a bash-quoting issue. It is a structural mismatch between the
regex pattern and the actual text being matched.

## Fix

Always inspect the exact entry format before writing validation regexes. When
text is wrapped in parentheses, include `\)` at the correct position in the
pattern. Prefer structural keyword validation (check for presence of key
substrings) over a single comprehensive regex — see the parent skill for the
recommended approach.
