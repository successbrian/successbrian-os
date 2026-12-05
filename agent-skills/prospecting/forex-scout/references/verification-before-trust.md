# Verification Before Trust — Ad-Hoc Filter Assertion

## When to use
After modifying ANY filter in a GitHub-commit-email harvesting script
(`forex_scout_v2.py`, `github_commit_email.py`, `options_scout.py`, etc.):
**never trust the run until you prove the new filters catch bad cases
and spare good ones.** A filter change that silently drops 3 real prospects
costs far more than 10 minutes of pre-run verification.

## Pattern (import the ACTUAL module, don't copy-paste the regex)

```python
#!/usr/bin/env python3
"""Verify filter changes against the production module's real functions."""
import importlib.util, sys

spec = importlib.util.spec_from_file_location(
    "scout", "/home/.../scripts/forex_scout_v2.py"
)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)   # runs module-level code (mkdir, consts) — safe, no network

failures = 0
def expect(label, cond):
    global failures
    if not cond: failures += 1
    print(f"  [{'PASS' if cond else 'FAIL'}] {label}")

# 1) The bad emails (from last cleanup) must now be junk.
for e in ["muhammadzainrajput82@gmail.com", "ubuntu@vps-6b3cdbec.vps.ovh.ca",
          "ubuntu@vps-6b3cdbec", "96pedroelias96@gmail.com", "lordrizwan17@gmail.com"]:
    expect(f"junk({e})", m.is_junk_email(e))

# 2) The good emails (from last run, already in DB) must NOT be junk.
for e in ["oigbokwe73@gmail.com", "kenan.kh2003@outlook.com", "simbabhonto@gmail.com",
          "ahmadzee26@gmail.com", "kartik.patil12@outlook.com"]:
    expect(f"clean({e})", not m.is_junk_email(e))

# 3) Name-based rejects still fire.
expect("Ben Dover rejected", m.infer_name("Ben Dover", "ben@blenton.io") == (None, None))

print(f"\nSUMMARY: {failures} failure(s)")
sys.exit(1 if failures else 0)
```

## Why import the module instead of copying regexes?
- Copying the pattern list into a test creates **drift** — you test a copy, not
  the running code. The module's `is_junk_email` / `infer_name` are the source
  of truth.
- Module-level side effects are benign (constants + `os.makedirs`). No network
  calls execute at import time.

## The boundary to test (common mistake)
Some rejects are **email-pattern** based (`is_junk_email`); others are
**name-based** (`infer_name`). Do NOT assert `is_junk_email` catches a
name-based reject — the email pattern may be perfectly clean. Example:
`ben@blenton.io` IS a clean email pattern; "Ben Dover" is rejected by the
slang-name rule in `infer_name`, NOT by an email junk pattern. Test each
function on the right cases.

## Exit-code contract
Run before every scheduled prospecting cron: `python3 verify_filters.py`
must exit 0. Gate the cron behind it — a filter regression should fail
fast rather than pollute `people.people`.
