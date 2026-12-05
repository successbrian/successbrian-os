# Aug 30 — Incremental Bookmark & Phrase Yield Calibration

## Problem: Static Date Window Causes High Recycle

The static `created_at_i>1722000000` (Aug 2024) window re-scans content already processed by other agents/crons → **38% duplicate rate** (59 of 89 candidates from 8 email-phrase queries were already in DB).

## Solution: Per-Phrase Incremental Bookmark

Track `last_processed_timestamp` per phrase and only pull HN comments newer than the last run.

```python
# Pseudo-schema for bookmark tracking
phrase_bookmarks = {
    "my email is": 1787905742,      # last processed created_at_i
    "reach me at": 1787800000,
    "email me at": 1787700000,
    "contact me at": 1787600000,
    "solo founder email": 1787500000,
    "indie founder email": 1787400000,
    "EIN business email": 1787300000,
    # ... etc
}
```

On each cron run:
1. Load bookmarks from persistent store (JSON file or DB table)
2. For each phrase, query HN with `numericFilters=created_at_i>{bookmark}`
3. Update bookmark to max `created_at_i` seen in this run
4. Persist updated bookmarks

## Phrase Yield Calibration (Aug 29 Validation)

| Phrase | Hits | Valid Business-Credit Fit? |
|--------|------|---------------------------|
| `\"solo founder\" \"email\"` | 32 | ⚠️ Mostly tech founders |
| `\"EIN\" \"business\" \"email\"` | 12 | ✅ Highest B2B intent yield |
| `\"indie founder\" \"email\"` | 4 | ✅ Better quality than "solo founder" |
| `\"raised seed\" \"email\"` | 2 | ⚠️ Often already-funded startups |
| `\"first-time founder\" \"email\"` | 1 | ✅ High intent, low volume |
| `\"build business credit\" \"email\"` | 1 | ✅ Exact intent match |
| `\"business credit score\" \"email\"` | 1 | ✅ Exact intent match |
| `\"my business\" \"email me\"` | 4 | ✅ |
| `\"my startup\" \"email me\"` | 3 | ✅ |
| All others (12 phrases) | 0 | ❌ No hits |

**Key insight:** HN users discuss startup funding/equity frequently but rarely discuss business credit/SBA/EIN in searchable ways. The most productive phrases are `\"solo founder\" \"email\"` (volume) and `\"indie founder\" \"email\"` (quality).

## Show HN / Ask HN Query Limitation

3+ quoted-phrase AND queries (e.g., `\"Show HN\" \"my business\" \"email\"`) return **0 hits** because HN's search treats them as strict AND. Use single phrases or two-phrase combos only.

## Name Derivation for Generic Email Local Parts

When email local part is generic (`me`, `contact`, `hello`, `support`), fall back to HN author handle + domain:

| Email | HN Author | Derived Name | Pattern |
|-------|-----------|-------------|---------|
| `me@cheney.yan` | `cheney-yan-syd` | Cheney, Yan | Domain parts |
| `support@iroh.computer` | `karissa` | Karissa, Iroh | Author + domain |
| `hello@ovasylenko.com` | `_alphageek` | Alpha, Ovasylenko | Handle cleaned + domain |
| `contact@thepassword.app` | `password-app` | Password, App | Handle split on hyphen |
| `contact@laleolanguage.com` | `gwd` | Gwd, Laleolanguage | Author handle as first + domain as last |
| `me@remoteworks.pro` | `me-remoteworks` | Me, Remoteworks | Author handle parts |
| `hackstrix99@gmail.com` | `sankalpnarula` | Sankalp, Narula | **Author handle IS a real name** |

**Key insight:** When HN author handle is a concatenated real name (e.g., `sankalpnarula`), split into first/last — often more accurate than email local part.