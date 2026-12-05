# Cycle Aug 28 — New Obfuscation Patterns & Yield Analysis

## New Email Obfuscation Patterns Discovered

### 1. Quoted Domain/TLD Pattern
```
"My email is my username at 'pm' dot 'me'"
→ 16bitvoid@pm.me
```
Regex:
```python
OBF_QUOTED_RE = re.compile(
    r'\b([A-Za-z0-9._%+-]+)\s+at\s+[\'"]([A-Za-z0-9.-]+)[\'"]\s+dot\s+[\'"]([A-Za-z]{2,})[\'"]\b',
    re.IGNORECASE)
```

### 2. "My Username" Pattern (uses HN author as local part)
```
"My email is my username at proton dot me"
"reach me at my username at fastmail dot fm"
→ {author}@proton.me, {author}@fastmail.fm
```
Regex:
```python
OBF_USERNAME_RE = re.compile(
    r'(?:my\s+)?username\s+at\s+[\'"]?([A-Za-z0-9.-]+)[\'"]?\s+dot\s+[\'"]?([A-Za-z]{2,})[\'"]?',
    re.IGNORECASE)

REACH_USERNAME_RE = re.compile(
    r'(?:reach\s+me\s+at|email\s+me\s+at|contact\s+me\s+at)\s+my\s+username\s+at\s+[\'"]?([A-Za-z0-9.-]+)[\'"]?\s+dot\s+[\'"]?([A-Za-z]{2,})[\'"]?',
    re.IGNORECASE)
```

## Cycle Results (Aug 28)

| Metric | Value |
|--------|-------|
| Phrase queries run | 8 |
| Comments scanned | 400 (50/query) |
| Business-context comments | ~45 |
| Raw emails extracted | ~25 |
| Valid after filtering | 10 |
| **Inserted (new)** | **10** |
| GitHub name resolution | 1/10 (crubier → Vincent Lecrubier) |
| HN-handle-as-name | 9/10 |

## Corporate Domain Ambiguity Flag

**skydio.com** caught by corporate filter but GitHub resolved to "Vincent Lecrubier" with Skydio email. Skydio is a drone company — could be employee, not founder. 

**Recommendation:** Add `skydio.com` to SKIP_DOMAINS unless manual review confirms founder status. For now, lead inserted but flagged for enrichment review.

## Name Quality Reality Check

Even with GitHub fallback, 90% of HN phrase-search prospects end up with HN-handle-as-name. The name_resolve/MSV enrichment pipeline is essential for these — they will flip `status='new'` → `processing`/`enriched` within minutes and attempt proper name resolution.

## Updated Yield Estimate

With 8 phrases × 50 hits = 400 comments scanned:
- ~45 have business context
- ~25 yield extractable emails
- ~10 pass all filters (corporate, role, placeholder, DB dedup)
- **~2.5% net yield from raw comments** (10/400)

This is consistent with Aug 27 cycle (~10/36 raw from phrase search, but different base).

## Files Modified This Cycle

- `scripts/hn_comment_scouter_template.py` — should be updated with new OBF_QUOTED_RE, OBF_USERNAME_RE, REACH_USERNAME_RE patterns
- `references/email-extraction-and-verification-aug27.md` — append new patterns to "Obfuscated email patterns handled" section