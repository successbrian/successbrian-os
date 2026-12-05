# Business-Credit-Specific Phrase Yields — Aug 29, 2026 Session

## Query

The cron task asked for "5-10 prospects" from Reddit/Twitter/business forums. Reddit
returned 403, Twitter returned 401, SearXNG returned generic Wikipedia/results. This
session ran 16 business-credit-specific HN Algolia comment-phrase queries alongside
the 8 standard email-offer phrases (from `email-phrase-search-aug12.md`).

## Phrase Yield Results

Searched via `https://hn.algolia.com/api/v1/search?query=...&tags=comment&hitsPerPage=50&numericFilters=created_at_i>1722000000`

### Business-credit-specific phrases (16 tested)

| Phrase | Hits | Notes |
|--------|------|-------|
| `"EIN" "business" "email"` | 12 | Best business-credit-specific yield |
| `"solo founder" "email"` | 32 | **Highest yield** — but mostly tech founders |
| `"indie founder" "email"` | 4 | Low volume but higher-quality founders |
| `"raised seed" "email"` | 2 | Very high intent — but mostly funded startups |
| `"first-time founder" "email"` | 1 | High intent, low volume |
| `"build business credit" "email"` | 1 | Exact-match intent, very low volume |
| `"business credit score" "email"` | 1 | Exact-match intent, very low volume |
| `"my business" "email me"` | 4 | Moderate yield (carried from aug27 skill) |
| `"my startup" "email me"` | 3 | Moderate yield (carried from aug27 skill) |
| `"indie hacker" "email me"` | 0 | No hits |
| `"Show HN" "our startup" "email"` | 0 | 3+ phrase AND too restrictive |
| `"Show HN" "my business" "email"` | 0 | 3+ phrase AND too restrictive |
| `"business credit" "email me"` | 0 | No hits (HN users don't discuss B2B credit) |
| `"SBA loan" "email"` | 0 | No hits |
| `"small business credit" "email"` | 0 | No hits |
| `"business funding" "reach me"` | 0 | No hits |

### Key insight

HN commentors discuss **startup funding, YC, equity, valuation** but rarely discuss
**business credit, SBA loans, EIN** in ways that surface via phrase search. The most
productive phrases are `"solo founder" "email"` (32 hits, volume) and `"indie founder" "email"`
(4 hits, higher quality).

### DB recycle rate

Of 89 candidates from the 8 standard email-phrase queries, **59 were already in DB**
(38% duplicate rate). Most duplicates came from re-scanning the 1-year date window
that other agents/cron cycles already processed.

**Mitigation:** Add an incremental `last_processed_date` bookmark per phrase so each
cron run only scans HN comments newer than the last run. The static `created_at_i>1722000000`
window (Aug 2024) is too broad and causes high recycle.

## Quality Filter — Refined (Aug 29)

### Owner self-identification phrases (KEEP)

```python
OWNER_PHRASES = [
    'my business', 'my startup', 'my company', 'my firm', 'my product',
    'i built', 'i started', 'i founded', 'i own', 'i run',
    'we run', 'we own', 'our business', 'our startup', 'our company',
    'our product', 'solo dev', 'solo founder', 'first-time founder',
    'side project', 'side hustle', 'passion project', 'bootstrapped',
    'self-funded', 'no funding', 'small business', 'indie founder',
    'i am the founder', 'i am a founder', 'we are the founders',
    'company credit', 'business credit', 'business loan', 'business funding',
    'sba loan', 'ein', 'working capital', 'merchant cash', 'llc',
    'incorporation', 'sole proprietorship', 'business owner', 'entrepreneur',
    'revenue', 'client', 'customer', 'product-market', 'raised', 'seed round',
    'valuation', 'scale', 'growth',
]
```

### Skip patterns (FREELANCER / JOB POSTER / CORPORATE EMPLOYEE)

```python
SKIP_PATTERNS = [
    'seeking work', 'location:', 'willing to relocate',
    'hiring', 'job opening', 'join our team', 'careers@',
    'looking to hire', 'full time', 'contract', 'resume',
    'frontend engineer', 'backend engineer', 'full-stack',
    'data engineer', 'devops', 'software engineer',
    'ml engineer', 'staff engineer', 'principal engineer',
    'recruiting', 'cto of', 'cofounder of', 'engineer at',
    'senior ', 'junior ', 'product manager',
]
```

### Corporate/university domain filter

```python
SKIP_DOMAINS = {'amd.com','adyen.com','stanford.edu','mit.edu','harvard.edu',
                'google.com','apple.com','meta.com','amazon.com','microsoft.com',
                'ibm.com','oracle.com','salesforce.com','github.com','nyu.edu'}
```

## False Positive Patterns (Aug 29)

| Email | Problem | Fix |
|-------|---------|-----|
| `email@edu.revilla.vaquero` | Parsing artifact — the comment text contained `edu.revilla.vaquero@gmail.com` (already in DB as "Edu Revilla Vaquero"). The scraper picked up `email@edu.revilla.vaquero` from an HTML-encoded context. | Validate that the domain has a proper TLD before insert. If domain has no standard TLD, flag as false positive. |
| `passiflorsproductions96@gmai.com` | "gmai.com" is NOT "gmail.com" — likely a copy-paste or HTML-encoding error | Cross-check TLD against known valid TLDs; flag non-standard TLDs for review. |
| `vincent.lecrubier@skydio.com` | Corporate employee, not founder — comment is a hiring post | Skip if comment contains `location:` + `careers` + `hiring` keywords. |
| `gavinh@nyu.edu` | Student/university email — not a business owner | Skip `.edu` domains entirely. |

## Name Derivation for HN-Sourced Prospects

When the email local part is generic (`me`, `contact`, `hello`, `support`), fall back
to HN author handle + domain:

| Email | HN Author | Derived Name | Pattern |
|-------|-----------|-------------|---------|
| `me@cheney.yan` | `cheney-yan-syd` | Cheney, Yan | Domain-based (cheney.yan → surname "Yan", first "Cheney") |
| `support@iroh.computer` | `karissa` | Karissa, Iroh | Author handle as first + product-domain as last |
| `hello@ovasylenko.com` | `_alphageek` | Alpha, Ovasylenko | Handle cleaned → "Alphageek" → "Alpha" + domain surname |
| `contact@thepassword.app` | `password-app` | Password, App | Handle split on hyphen |
| `contact@laleolanguage.com` | `gwd` | Gwd, Laleolanguage | Author handle as first + domain as last |
| `me@remoteworks.pro` | `me-remoteworks` | Me, Remoteworks | Author handle parts |
| `hackstrix99@gmail.com` | `sankalpnarula` | Sankalp, Narula | **Author handle is a real name** — "sankalpnarula" → "Sankalp Narula" |

**Key insight:** When HN author handle is a concatenated real name (e.g., `sankalpnarula`),
split into first/last. This is often more accurate than the email local part.

## Show HN / Ask HN Story Search

3+ quoted-phrase AND queries (e.g., `"Show HN" "my business" "email"`) return **0 hits**
because HN's search treats them as strict AND. For story-based prospecting, use single
phrases or search stories separately from comments.

## GitHub Rate Limiting

Unauthenticated GitHub API: **60 requests/hour** — insufficient for high-throughput
repo mining. This session's 6 repo-search queries (30 repos total) consumed the budget
for ~6 repos per query before rate-limiting kicked in. Authenticated token needed for
effective GitHub bank runs.

## Session Result

- Phase 1 (8 email-phrase queries): 89 valid → 59 duplicates → 30 new
- Phase 2 (16 business-credit-specific queries): 3 new prospects
- Phase 3 (quality filter): 9 curated business owners
- DB insert: 8 new people + 1 email added to existing person (Cheney Yan)
- Total inserted: 9 prospects (8 people × 3 tags + 1 email enrichment)
