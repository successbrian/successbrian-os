# Crypto Scout Sep 19 2026 Cycle Report

## Context
Reddit ❌ (403), Twitter ❌ (401/301), YouTube ❌ (dead). GitHub = sole channel.

## Results
- 128 net new crypto-scout leads (DB: 555→683 new people, 3,071→3,249 emails)
- Direct clone sweep: `--filter=blob:none --no-checkout` on 8 repos
- Top repos: flashbots/mev-inspect-py (524 fresh), noir-lang/noir (4,389 fresh)
- 23 leads with major crypto company emails (Coinbase, Uniswap, OKX/OKG, Ledger, IOHK, Parity, Anza, Streamr)

## GitHub Search API: Compound Query Pitfall (NEW)
**Sep 19 discovery:** Compound GitHub Search queries combining multiple topic filters + star ranges return `total_count: 0` with 200 OK for crypto/blockchain niches. Simple single-keyword queries work fine.

| Query | Result |
|-------|--------|
| `crypto stars:>50` | 2,140 repos ✓ |
| `bitcoin ethereum language:go` | 181 repos ✓ |
| `crypto wallet infrastructure rust stars:30..500` | 0 repos ❌ |
| `DAO governance tool ethereum stars:30..500` | 0 repos ❌ |
| `defi ethereum` | 4,111 repos ✓ |

**Fix:** Start broad, add filters incrementally. Full query bank in `github-lead-mining/references/crypto-search-queries.md`.

## Rate Limits (Sep 19 verification)
- Search API: 10 req/min (X-RateLimit-Limit: 10, separate from core)
- Core API: 60 req/hr (X-RateLimit-Limit: 60)
- Both limits hit independently — check BOTH in rate_limit response

## Technique Notes
- `--filter=blob:none --no-checkout` massively outperforms depth clones for mature repos
- Direct clone is zero API cost — use when searches return 0 or rate-limited
- Pipeline script has known DB host bug: use `host='/var/run/postgresql'` not `host='localhost'`
