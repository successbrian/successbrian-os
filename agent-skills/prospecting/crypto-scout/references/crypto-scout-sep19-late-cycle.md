# Crypto Scout Sep 19 Late Cycle Results

## Context
DB at 3,552 people / 3,515 emails (mature niche, >3000 threshold). All social platforms confirmed dead (Reddit 403, Twitter 401, YouTube dead). GitHub API at 60/60 rate limit available.

## Strategy
For mature niches with full API budget available, use GitHub API to identify FRESH repo categories (wallet SDKs, account abstraction, exchange APIs) NOT in prior clone banks, then sweep with `--filter=blob:none --no-checkout` (zero API cost, full contributor coverage).

## Repos Swept (5)

| Repo | Ecosystem | Raw Contacts | Valid | Net-New |
|------|-----------|-------------|-------|---------|
| coinbase/coinbase-wallet-sdk | Wallet SDK | 1,363 | 39 | 39 |
| safe-global/safe-core-sdk | Account Abstraction | 1,746 | 30 | 30 |
| enzymefinance/protocol | DeFi Portfolio | 6,156 | 19 | 19 |
| okx/go-wallet-sdk | Multi-chain Wallet | 274 | 10 | 10 |
| 1inch/1inchProtocol | DeFi Aggregation | 297 | 5 | 5 |

## Results
- 80 net-new people inserted (IDs 290785952-290786031)
- DB after: 3,632 people / 3,601 emails
- 6 duplicates skipped (2 intra-batch, 4 pre-existing cross-source)
- 5 quality fixes applied (bad primary emails, reversed names)

## High-Yield Domains Confirmed
- **@coinbase.com**: 29 unique emails from coinbase-wallet-sdk, largest fresh pool found in a single repo
- **@safe.global**: 4 leads from safe-core-sdk (Safe{Core} core team)
- **@okg.com**: OKX wallet SDK, high-value corporate domain (per Sep 18 finding)
- **@gnosis.io**: Gnosis ecosystem

## Lessons for Next Cycle
1. Coinbase wallet SDK is the single highest-yield fresh repo this cycle: 39 leads from one repo
2. Wallet SDK repos (Coinbase, OKX, Safe) maintain 70%+ fresh rates when DeFi protocol repos are 95%+ saturated
3. Exchange/wallet repos have contributor pools completely distinct from DeFi protocol devs
4. When mature niche + API available: use API to find NEW categories, then clone with full-contributor sweep

## Next Targets Recommended
- coinbase/coinbase-sdk (Coinbase SDK, massive repo, not yet swept)
- web3js/web3.js or ethers-io/ethers.js (wallet SDK infrastructure)
- blockstream/liquid (Bitcoin DeFi, distinct from Ethereum DeFi)
