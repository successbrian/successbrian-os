# Crypto Scout Sep 19 2026 — GitHub Wallet Sweep

## Context
All social platforms confirmed dead (Reddit 403, Twitter 401/301, YouTube dead, HN Algolia saturated). GitHub commit email extraction was sole channel. 60/60 API quota available.

## Repos Cloned (full-contributor sweep: `--filter=blob:none --no-checkout`)
| Repo | Ecosystem | Unique Authors |
|------|-----------|---------------|
| trustwallet/wallet-core | Multi-chain wallet | 211 |
| OneKeyHQ/app-monorepo | Hardware wallet | 111 |
| radixdlt/radixdlt-scrypto | Radix DeFi | 102 |
| aave/aave-v3-core | DeFi lending | 39 |
| mstable/mStable-contracts | Stablecoin DeFi | 27 |
| sablier-labs/legacy-contracts | DeFi streaming | 8 |

## Results
- 498 unique author|email pairs extracted
- 147 passed name+email quality filters
- 139 unique emails in batch
- 102 fresh vs DB (73% fresh rate)
- 12 new leads inserted (IDs 290755480-488, 290755532-534)
- 9 of 12 already enriched by pipeline within minutes

## Key Findings
1. Wallet repos maintain high fresh rates while core DeFi protocol repos (Aave, Uniswap, Compound) are 95%+ saturated. Trust Wallet and OneKey are highest-yield targets.
2. 73% fresh rate confirms DB has significant room for more GitHub-derived wallet/DeFi leads.
3. `--filter=blob:none --no-checkout` sweep on wallet repos yields 100-200 unique authors in <15 seconds per repo.
4. Adjacent ecosystem repos (Radix, Sablier) also productive when primary repos saturate.

## Recommendation for next cycle
Target wallet-adjacent repos: Web3.js, ethers.js, WalletConnect, RainbowKit, wagmi. These feed into wallet ecosystem and are likely still fresh.
