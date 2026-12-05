# Double-Backslash Gotcha in write_file (Aug 28 2026)

## The Problem

When `write_file` creates or updates a Python script containing regex patterns as raw strings, it can silently corrupt double-backslash sequences.

**Symptom**: `EMAIL_RE.search('john.doe@gmail.com')` returns `None` despite the pattern appearing correct in source. The `extract_lead` function returns 0 results for every feed.

**Root cause**: A copied raw-string regex like `r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'` when redefined in test code compiles to `\\.` (escaped backslash → literal backslash in regex), not `\.` (dot-escape). The difference is invisible in source but catastrophic for matching.

**Verification**:
```python
# From the actual script (correct — loaded via importlib):
EMAIL_RE_from_file = re.compile('[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
EMAIL_RE_from_file.search('john.doe@gmail.com')  # → <re.Match>

# From copy-pasted raw string (broken):
EMAIL_RE_broken = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}')
EMAIL_RE_broken.search('john.doe@gmail.com')  # → None
```

## The Fix: importlib

Instead of copy-pasting regex patterns from a script into test/verification code, load the actual script directly:

```python
import importlib.util

spec = importlib.util.spec_from_file_location(
    "podcast_script",
    "/home/successbrian/scripts/general_scout_podcast_scrape_0821.py"
)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

# Now use the ACTUAL functions with correct patterns
EMAIL_RE = mod.EMAIL_RE
extract_lead = mod.extract_lead

# Verify
assert EMAIL_RE.search('john.doe@gmail.com') is not None
```

This was validated Aug 28 2026: loading via `exec_module` returned `True` for all 7 extraction-path tests; copy-pasting returned `False` for 4 of 7 due to the double-backslash artifact.

## Verification Script Pattern

For any guard changes or regex edits to production scripts, write a standalone `hermes-verify-*.py` in `/tmp` that loads the actual module via importlib and tests edge cases:

```python
import importlib.util, sys

spec = importlib.util.spec_from_file_location(
    "podcast_script",
    "/home/successbrian/scripts/general_scout_podcast_scrape_0821.py"
)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

# Now test the ACTUAL extract_lead, EMAIL_RE, _valid_email, etc.
test_xml = '''<?xml version="1.0"?><rss><channel><title>Test</title>
<itunes:owner><itunes:name>John Doe</itunes:name><itunes:email>john.doe@gmail.com</itunes:email></itunes:owner>
</channel></rss>'''

result = mod.extract_lead(test_xml, "Fallback", "http://ex.com")
assert result == [("John Doe", "john.doe@gmail.com")], f"Got {result}"
```

Run it: `python3 /tmp/hermes-verify-podcast-extract.py`

## Prevention

1. After editing production scripts via `write_file`, always verify regex patterns with `importlib` loading
2. Use `python3 -m py_compile script.py` to catch syntax errors (does not catch semantic regex errors)
3. For critical guards (email, business-name), run the importlib verification before declaring the edit complete
4. Never redefine functions from a script in test code — load the actual module
