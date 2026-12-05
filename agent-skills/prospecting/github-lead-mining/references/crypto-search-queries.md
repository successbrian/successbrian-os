# Crypto/Blockchain GitHub Search Queries — Working Patterns

**Context:** Reddit (403), Twitter (401), YouTube (dead) — GitHub is the sole prospecting channel for crypto.

## Pitfall: Compound Queries Return Zero

GitHub Search API queries combining multiple topic filters + star ranges + language can return `total_count: 0` even when simple queries return thousands of results. This is NOT a rate-limit issue — the API returns 200 OK with empty items.

**Queries that return 0 results (Sep 19 2026 verification):**
- `crypto wallet infrastructure rust stars:30..500` → 0
- `DAO governance tool ethereum stars:30..500` → 0
- `crypto merchant payment bitcoin stars:30..300` → 0
- `MEV searcher ethereum rust stars:30..500` → 0
- `crypto quant trading python stars:30..500` → 0

**Queries that return results (same day):**
- `bitcoin ethereum language:go` → 181 repos
- `crypto stars:>50` → 2,140 repos
- `bitcoin stars:>100` → 1,211 repos
- `defi ethereum` → 4,111 repos
- `ethereum` → 98,255 repos

## Working Pattern for Fresh Repo Discovery

Start with broad, simple queries. Add filters incrementally. Star-range filters (30..500) work fine when combined with a single topic keyword, but multi-keyword compound queries often collapse to zero.

### Recommended Crypto Query Bank

```
# Tier 1: Broad (always returns results)
crypto stars:>50
defi ethereum
bitcoin stars:>100
ethereum

# Tier 2: Narrowed (single keyword + stars)
defi stars:50..500
solana stars:50..500
lightning network bitcoin stars:50..500
monero stars:50..200
rust bitcoin stars:50..200

# Tier 3: Category-specific (single term + stars + date filter for fresh)
crypto payment processor stars:30..300 created:>2025-01-01
DAO governance ethereum stars:30..300 created:>2025-01-01
crypto analytics stars:30..300 created:>2025-01-01

# Tier 4: Language-filtered (use after Tier 1-3 identify the ecosystem)
bitcoin ethereum language:go
bitcoin ethereum language:python
defi ethereum smart contract
```

## Rate Limits

- **Search API**: 10 requests/minute (separate from core limit). Space queries 35s+ apart.
- **Core API**: 60 requests/hour (unauthenticated). Each search counts against this too.
- Check remaining: `curl -s https://api.github.com/rate_limit` — look at BOTH `resources.core` AND `resources.search` in the response.
- **Sep 19 2026**: Search API showed X-RateLimit-Limit: 10, X-RateLimit-Remaining: 8 (after 2 calls). Core limit showed 52/60. These are SEPARATE budgets.

## Fallback When Searches Return 0

If a query returns 0 results:
1. Try a simpler query (remove star range, language filter, or one keyword)
2. If all searches fail but Core API shows remaining calls, the query syntax is the issue, not rate limit
3. If rate-limited (403), pivot immediately to direct clone of known repos — zero API cost
4. Never wait or retry on empty results — rephrase the query
