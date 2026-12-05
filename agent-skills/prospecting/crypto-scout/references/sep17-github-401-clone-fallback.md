# Crypto Scout Session — Sep 17, 2026

## Context
GITHUB_TOKEN env var was EMPTY (length 0). API returned HTTP 401 "Bad credentials" (NOT rate-limit 403). YouTube saturated. Reddit/Twitter blocked. Direct git clone was the only viable path.

## Cross-Reference
Full results and methodology documented in `crypto-social-prospecting` skill: `references/crypto-prospecting-session-sep17-2026.md`. This file is the crypto-scout-specific entry.

## Key Distinction: 401 vs 403
- **403 Rate-limit**: Wait ~1 hour, or obtain GITHUB_TOKEN with `public_repo` scope
- **401 Bad/empty token**: Check `${#GITHUB_TOKEN}` — likely empty. Pivot to git clone immediately. Do NOT waste time on API calls.

## Pipeline Status
- GitHub Search API: UNAVAILABLE (401)
- YouTube: SATURATED (0 net-new from Sep 16 run)
- Reddit/Twitter: BLOCKED
- Git Clone: OPERATIONAL — 9 net-new from ethereum/web3.py + Uniswap/v3-subgraph

## See Also
- `crypto-social-prospecting` skill — full workflow, pitfalls, and Sep 17 session details
- `references/crypto-prospecting-session-sep17-2026.md` — complete candidate list and DB state