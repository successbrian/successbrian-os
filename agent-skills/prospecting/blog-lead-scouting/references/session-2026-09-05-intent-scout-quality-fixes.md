# Session 2026-09-05: Intent Blog Scout — Quality Filtering Fixes

## Context
Ran `scripts/blog_scout_intent_run.py` targeting GitHub blog-intent queries + Mastodon v2 search.
12 prospects initially inserted → 2 removed post-quality-check → **10 final prospects**.

See `references/session-2026-09-05-intent-targeted-blog-scout.md` for the prior run's approach.

## Quality Issues Found & Fixed

### 1. `contact@` emails are not personal inboxes
**Problem**: Mastodon search returned account "contact@kono.pub 🇫🇷" with email `contact@kono.pub`.
The `contact@` prefix is a contact-form address, not a personal email.

**Fix**: Added `'contact@'` to `bot_indicators` in `is_valid_candidate()`.

### 2. Email-like Mastodon display names
**Problem**: Display name was literally `"contact@kono.pub 🇫🇷"` — the email was used as the name.

**Fix**: Added `if '@' in name_l: return False` early in `is_valid_candidate()`.

### 3. Company/role names in ANY position (not just first name)
**Problem**: "AgentGrow Publisher" / sandesh.rane@uzonova.com passed validation because
the company-name check only examined `name_parts[0]` ("AgentGrow"), missing "Publisher"
in the last-name position.

**Fix**: Changed from:
```python
if name_parts and name_parts[0].lower() in COMPANY_NAME_INDICATORS:
```
To:
```python
for part in name_parts:
    if part.lower() in COMPANY_NAME_INDICATORS:
        return False
```

## Verification
Ad-hoc verification script tested 12 edge cases against the patched `is_valid_candidate()`:
- All 12 PASS (including "AgentGrow Publisher" → rejected, "contact@kono.pub" → rejected)
- DB cross-check: 10 prospects, 10 emails, all JOIN-verified

## 10 Prospects Inserted (IDs 288686840–288686851)
8 clearly valid (gmail/googlemail + real names) + 2 marginal (dev domain + contact@ on personal domain).
Full table in the session deliverables.
