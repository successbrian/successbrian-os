# Bug: PERSONAL_DOMAINS Allowlist Broke Podcast RSS Email Extraction

**Date:** 2026-08-28
**Method:** general-scout:podcast-rss
**Symptom:** 0 leads inserted despite 169 feeds with email found (319 podcasts checked)
**Root cause identified and fixed.**

---

## What went wrong

The script `general_scout_podcast_scrape_0821.py` (and all variants up to 0828 fresh) used this filter:

```python
PERSONAL_DOMAINS = frozenset((
    "gmail.com", "yahoo.com", "outlook.com", "me.com", "icloud.com",
    "aol.com", "hotmail.com", "msn.com", "live.com", "comcast.net",
    # ... ~20 domains only
))
```

And `_valid_email()` rejected any email whose domain wasn't in that frozenset:

```python
if domain not in PERSONAL_DOMAINS:
    return None  # REJECTED
```

This silently drops ALL custom-domain emails from podcast creators — even completely legitimate personal-creator addresses like:

- `wecare@theaipoweredentrepreneur.com` (custom domain, real person)
- `douglas.soltys@betakit.com` (custom domain, real person)
- `women8nit@gmail.com` (gmail — passes)
- `FRod16@cox.net` (ISP domain — passes)

The gmail.com and cox.net addresses passed. Every custom-domain address failed silently.

---

## The correct filter (from podcast_email_scout.py)

Podcast creator emails commonly use custom domains — this is normal and expected. The right filter:

```python
GENERIC_LOCAL = {"info", "hello", "support", "admin", "podcast", "contact", "press", "team"}

HOSTING_HOSTS = {
    "mg-eu.acast.com", "mg-us.anchor.fm", "anchor.fm", "feeds.anchor.fm",
    "rss.anchor.fm", "podiant.co", "simplecast.com", "simplecast.io",
    "buzzsprout.com", "libsyn.com", "libsyn.org", "fame.so", "fountain.fm",
    "megaphone.fm", "acast.com", "acast.io", "spreaker.com", "podbean.com",
    "soundcloud.com", "transistor.fm", "mave.digital",
}

def _is_valid_email(email):
    if not email or "@" not in email:
        return False
    local, _, host = email.lower().partition("@")
    if local in GENERIC_LOCAL:
        return False
    if host in HOSTING_HOSTS:
        return False
    return True
```

Accept everything else — custom domains are valid. Reject only generic role-prefixes and known podcast hosting providers.

---

## How to verify a new podcast script

Before running any podcast scrape script:

```python
# Quick validation check
test_emails = [
    ("wecare@theaipoweredentrepreneur.com", True),   # custom domain — should PASS
    ("douglas.soltys@betakit.com", True),           # custom domain — should PASS
    ("women8nit@gmail.com", True),                   # gmail — should PASS
    ("FRod16@cox.net", True),                        # ISP domain — should PASS
    ("info@example.com", False),                      # generic prefix — should FAIL
    ("hello@anchor.fm", False),                      # hosting provider — should FAIL
    ("support@buzzsprout.com", False),               # hosting provider — should FAIL
]
for email, expected in test_emails:
    result = _is_valid_email(email)
    status = "PASS" if result == expected else "FAIL"
    print(f"{status}: {email} → {result} (expected {expected})")
```

---

## Fixed scripts (TWO approaches)

### 1. **Blocklist approach (RECOMMENDED — comprehensive)**
**File:** `/home/successbrian/scripts/general_scout_podcast_fixed_0828.py`

- Replaces `PERSONAL_DOMAINS` allowlist with `GENERIC_LOCAL` + `HOSTING_HOSTS` blocklist
- All other domains (custom, .org, business, ISP) accepted
- Also fixes `re_search` → `re.search` typo that was introduced during editing
- **Verified:** 131 new leads inserted (vs 0 before fix)

### 2. **Widened allowlist approach (PARTIAL — still rejects some valid)**
**File:** `/home/successbrian/scripts/general_scout_podcast_fresh_0827.py`

- Widens `PERSONAL_DOMAINS` frozenset to include more personal domains: protonmail.com, proton.me, gmx.com, zoho.com, yandex.com, mail.com, fastmail.com, tutanota.com, mac.com
- Still uses allowlist logic: `if domain not in PERSONAL_DOMAINS: return None`
- **Partial success:** Found new leads in fresh 56-term rotation (Aug 29) because many podcast creators in music/hobby/wellness niches use gmail/yahoo/outlook/protonmail
- **Limitation:** Still rejects custom domains (e.g., `@theaipoweredentrepreneur.com`, `@betakit.com`) — these will be missed in niches where creators use custom domains
- **Use case:** Quick fix for term rotation; use blocklist script for production

---

## Recommendation

**Use `general_scout_podcast_fixed_0828.py` (blocklist) for all future production runs.** The widened-allowlist `fresh_0827.py` works for term rotation testing but will miss custom-domain creators. The blocklist approach is the correct long-term fix.

When rotating terms, use the blocklist script with the fresh 0827 TERMS list.