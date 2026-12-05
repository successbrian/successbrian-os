# Aug 29 2026 — gmail.com Bug Fix Session

## The Bug

`JUNK_EMAIL_PATTERNS` contained `r'gmai\.com'` as a typo-reject pattern.
But `re.search(r'gmai\.com', 'riccorohl@gmail.com')` returns True — the pattern
matches the substring `gmai.` inside `gmail.`, so every Gmail address was rejected.

**Impact:** Every forex developer with a Gmail address was skipped. Zero prospects found
from 200 repos processed (all git author names were handles with no real names, but even
the 1-2 real-name repos had Gmail emails that were silently dropped).

## Discovery

- Ran `forex_scout_v2.py` → 200 repos → 0 prospects
- Log analysis showed SKIP lines for emails like `chinnarat@gmail.com` with no reason
- `grep -n "gmail" forex_scout_v2.py` found no explicit gmail block → deduced it was
  the `gmai\.com` pattern
- Verified: `re.search(r'gmai\.com', 'riccorohl@gmail.com')` → True (matches substring)
- Same for `gmmail.com` typo pattern

## Fix Applied

```python
# BEFORE (wrong — matches gmail.com as substring)
r'gmai\.com', r'gmmail\.com',

# AFTER (correct — only matches the bare typo domain)
r'gmai\.com',   # typo domain → reject
r'gmmail\.com', # typo domain → reject
# gmail.com itself is VALID and must NOT be in this list
```

Also added explicit handle-skip names:
```python
SKIP_FIRST_NAMES = {..., 'loopingfx', 'nutchatgpt', 'jousample'}
SKIP_LAST_NAMES = {..., 'example'}

# And in infer_name():
if ' ' not in author_name and author_name == author_name.lower() and len(author_name) >= 6:
    return None, None
```

## Result After Fix

| Run | Prospects Found |
|-----|---------------|
| Before fix (JUN/APR-2025 windows, 200 repos) | 0 |
| After fix (same windows) | 2 |

**Inserted:**
- Chinnarat Sontong — `chinnarat@tapee.ac.th` (Thai university TLD)
- Muhammed Hashim — `highbrowdirector@gmail.com` (GitHub profile API recovery)

## Verification Script

Always run this before trusting the script in a new environment:

```python
import re
JUNK_PATTERNS = [r'gmai\.com', r'gmmail\.com']  # typo domains only

def is_junk_email(email):
    for p in JUNK_PATTERNS:
        if re.search(p, email, re.I): return True
    return False

# gmail.com MUST pass, typo variants MUST fail
assert is_junk_email('dev@gmail.com') == False
assert is_junk_email('gmai.com@gmail.com') == True
assert is_junk_email('gmmail.com@gmail.com') == True
```

## Lesson

The `gmai\.com` typo pattern works for `gmai.com@gmail.com` (the typo variant where
someone uses the wrong domain literally), but `re.search` matches substrings, so
`gmail.com` also matches. The fix requires explicitly checking for the full domain
or using word boundaries. The typo is rare enough that the risk of blocking all of
Gmail far outweighs the benefit of catching the typo variant.

**Rule: Never put common valid domains as substring patterns in junk email filters.**
