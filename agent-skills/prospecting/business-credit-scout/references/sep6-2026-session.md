# Sep 6 2026 — Business Credit Scout Session

## Working Sources Confirmed
- **HN Algolia API + Firebase profiles** = only working source
- Reddit: 403 on all subreddits (smallbusiness, entrepreneur, startups, llc, business)
- Twitter/X: 401 without bearer token
- SearXNG: generic results for business queries
- GitHub fresh SMB repo bank: saturated (all 15 candidates already in DB)

## New Scripts Created
| Script | Purpose | Result |
|--------|---------|--------|
| `credit_scout_hn_broad.py` | Broad HN phrase search (34 business-context phrases) | 42 valid emails, 1 resolved name (bottleneck: name extraction) |
| `credit_scout_showhn.py` | Show HN founders → GitHub commit emails | 0 inserted (GitHub API rate-limited: 10 req/min unauthenticated) |

## Rate-Limiting Patterns
- GitHub Search API (commits): 10 req/min unauthenticated
- GitHub Core API (users): 60 req/hr unauthenticated
- HN Algolia: no practical limit observed
- HN Firebase: no practical limit observed

## Name Resolution Bottleneck
HN comment emails rarely include real names in comment text. Primary name sources (in order):
1. Email local-part parsing (first.last@, first_last@, first-last@)
2. HN Firebase profile `about` field
3. GitHub commit author name (when username matches)
4. GitHub profile name (rate-limited)
5. Domain-derived surname (personal domains)

## 24h Results Summary
- **Total inserted:** 31 prospects
- **Enriched by MSV pipeline:** 22
- **New (awaiting enrichment):** 9
- **Scripts run:** credit_scout_hn.py (3), credit_scout_hn_broad.py (1), credit_scout_freshpass.py (5), credit_scout_sweep.py (running, 11+ so far)

## Quality Filter Notes
- credit_scout_v3.py has extensive BRAND_WORDS, JUNK_WORDS, TLD_SEGS filters
- Corporate domains (amd.com, intel.com, google.com, etc.) now in SKIP_DOMAINS
- Role prefixes (info@, contact@, hello@, admin@, etc.) filtered
- Placeholder local-parts (me@, you@, test@, example@) filtered unless personal domain matches surname

## Files in This Session
- scripts/credit_scout_hn_broad.py — broad phrase search with business-context expansion
- scripts/credit_scout_showhn.py — Show HN + GitHub commit extraction (rate-limited)