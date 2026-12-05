# Bug: PERSONAL_DOMAINS Allowlist Broke Podcast RSS Email Extraction

**Date:** 2026-08-28
**Script:** `general_scout_podcast_scrape_0827.py` and `general_scout_podcast_scrape_0821.py`
**Symptom:** 0 leads inserted despite 169 feeds with email found (319 podcasts checked, 20 fresh niches)
**Impact:** All custom-domain podcast creator emails silently rejected — only ~20 hardcoded domains passed
**Root cause identified and fixed in `general_scout_podcast_fixed_0828.py`.**

---

## What went wrong

Both the 0821 and 0827 scripts used this filter:

```python
PERSONAL_DOMAINS = frozenset((
    "gmail.com", "yahoo.com", "outlook.com", "me.com", "icloud.com",
    "aol.com", "hotmail.com", "msn.com", "live.com", "comcast.net",
    # ... ~20 domains total
))

def _valid_email(email):
    ...
    if domain not in PERSONAL_DOMAINS:
        return None  # SILENTLY REJECTED
```

This silently drops ALL custom-domain emails from podcast creators — even completely legitimate personal-creator addresses:

| Email | Domain type | Old result | Should be |
|-------|------------|-----------|----------|
| `wecare@theaipoweredentrepreneur.com` | custom | REJECTED | ACCEPT |
| `douglas.soltys@betakit.com` | custom | REJECTED | ACCEPT |
| `live@techtalkscentral.com` | custom | REJECTED | ACCEPT |
| `women8nit@gmail.com` | gmail | ACCEPTED | ACCEPT |
| `FRod16@cox.net` | ISP | ACCEPTED | ACCEPT |

Only gmail.com, cox.net etc. passed. Every creator using their own domain was silently dropped.

---

## The correct filter (from `podcast_email_scout.py`)

Podcast creator emails commonly use custom domains — this is the norm, not the exception. The right approach is a **blocklist** of bad actors, not an allowlist of good domains.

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

Accept everything else — custom domains, .org domains, any legitimate business domain.

---

## Diagnosis timeline

1. Ran fresh-niche script (0821 variant): 319 podcasts checked, 169 feeds with email found, **0 inserted**
2. Confirmed iTunes API returned results correctly (5 test terms showed feedUrls)
3. Confirmed feeds were being fetched (buzzsprout feed returned 37KB of XML)
4. Confirmed `<itunes:owner>` blocks were found in feeds
5. Confirmed `itunes:email` tags existed inside those blocks (`wecare@theaipoweredentrepreneur.com`)
6. Confirmed email regex matched the addresses
7. Traced the failure to `_valid_email()` — `theaipoweredentrepreneur.com` not in `PERSONAL_DOMAINS`
8. Found the allowlist was only ~20 domains; custom domains never passed

## Verification test (always run after editing any podcast script)

```python
test_emails = [
    ("wecare@theaipoweredentrepreneur.com", True),   # custom domain — PASS
    ("douglas.soltys@betakit.com", True),           # custom domain — PASS
    ("women8nit@gmail.com", True),                   # gmail — PASS
    ("FRod16@cox.net", True),                        # ISP domain — PASS
    ("info@example.com", False),                     # generic prefix — FAIL
    ("hello@anchor.fm", False),                    # hosting provider — FAIL
    ("support@buzzsprout.com", False),             # hosting provider — FAIL
    ("editor@megaphone.fm", False),                 # hosting provider — FAIL
]
for email, expected in test_emails:
    result = _is_valid_email(email)
    status = "✓" if result == expected else "✗ FAIL"
    print(f"{status}: {email} → {result} (expected {expected})")
```

---

## Fixed script

**File:** `/home/successbrian/scripts/general_scout_podcast_fixed_0828.py`

Key changes from 0821/0827:
- Removes `PERSONAL_DOMAINS` frozenset
- Adds `GENERIC_LOCAL` + `HOSTING_HOSTS` blocklists
- Renames `_valid_email` → `_is_valid_email` with blocklist logic
- Also fixes `re_search` → `re.search` typo introduced during editing

**Result:** 131 new leads inserted in same run that previously returned 0.