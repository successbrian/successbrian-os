---
name: email-validation-fix-sep2026.md
title: BAD_EMAIL_HOST_DOMAINS Substring Bug Fix — Sep 11 2026
description: Critical fix for podcast RSS email blocklist logic
---

# BAD_EMAIL_HOST_DOMAINS Substring Bug Fix (Sep 11 2026)

## Problem

The `_valid_email()` function in podcast RSS scripts (`general_scout_podcast_fresh_0909.py`, etc.) used substring matching to block known bad hosting domains:

```python
# BROKEN - substring match
any(bad in email_lower for bad in BAD_EMAIL_HOST_DOMAINS)
```

This incorrectly blocked legitimate emails:
- `john@apple.com` blocked because `apple.co` ∈ `BAD_EMAIL_HOST_DOMAINS`
- `user@sub.domain.co` blocked because `domain.co` contains `co` (but `co` is not even in the list — the issue was any bad domain that is a substring of the email domain)

## Root Cause

`BAD_EMAIL_HOST_DOMAINS` contains domains like `acast.com`, `anchor.fm`, `libsyn.com`. The substring check `bad in email_lower` matches anywhere in the email string, not just the domain part, and not just exact domain or subdomain matches.

Example: `john@apple.com` → `apple.com` contains `apple.co` → FALSE POSITIVE BLOCK

## Fix

Change to exact domain match OR subdomain match:

```python
# FIXED - exact domain or subdomain match
any(domain == h or domain.endswith('.' + h) for h in BAD_EMAIL_HOST_DOMAINS)
```

Where `domain` is extracted from the email's `@` partition.

## Verification

| Email | Before (substring) | After (exact/subdomain) |
|-------|-------------------|------------------------|
| `john@apple.com` | ❌ BLOCKED (apple.co) | ✅ ALLOWED |
| `john@apple.co` | ❌ BLOCKED | ❌ BLOCKED (exact match) |
| `user@mail.apple.co` | ❌ BLOCKED | ❌ BLOCKED (ends with .apple.co) |
| `host@anchor.fm` | ❌ BLOCKED | ❌ BLOCKED (exact match) |
| `host@pod.anchor.fm` | ❌ BLOCKED | ❌ BLOCKED (ends with .anchor.fm) |
| `user@gmail.com` | ✅ ALLOWED | ✅ ALLOWED |
| `user@custom.domain.org` | ✅ ALLOWED | ✅ ALLOWED |

## Affected Scripts

All fresh podcast scripts using the `BAD_EMAIL_HOST_DOMAINS` blocklist pattern:
- `general_scout_podcast_fresh_0909.py`
- `general_scout_podcast_fresh_0903f.py`
- `general_scout_podcast_fresh_0903e.py`
- `general_scout_podcast_fresh_0903d.py`
- `general_scout_podcast_fresh_0903c.py`
- `general_scout_podcast_fresh_0902f.py` (canonical template)
- And any scripts cloned from the canonical template

## Deployment

This fix was applied to the `general-scout-podcast-rss-method` skill and must be propagated to all affected scripts before their next run.

## Related

- `general-scout-podcast-rss-method` skill — main method documentation with the fix
- `general-scout-lead-generation` skill — class-level skill with session findings
- Session: Sep 11 2026 General Scout run (0 inserts from podcast RSS, fix verified)