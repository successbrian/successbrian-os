# Sep 17 2026 Crypto Scout Session Results

## Platform Status (Confirmed)
- **Reddit**: 403 DEAD (login wall, JSON API 302→HTML)
- **Twitter/X**: 401 DEAD (API blocked, Nitter offline)
- **YouTube**: 200 but SATURATED (about pages JS-walled; 0 net-new after 40+ channels)
- **HN Algolia crypto search**: 0 hits for crypto/bitcoin/defi queries (empty, not saturated)

## GitHub Search API: Star-Range Queries (NEW technique, Sep 17)
When standard queries return saturated repos, add star-range filters to find fresh mid-size repos. With only 26/60 API budget, 5 queries returned 25 fresh repos.

**Queries that found fresh repos:**
- `bitcoin ethereum stars:10..500` → 10 repos: cointop-sh/cointop, yjjnls/awesome-blockchain, banbox/banbot, okx/go-wallet-sdk, markcheno/go-quote
- `defi ethereum stars:10..500` → 5 repos: mstable/mStable-contracts, panaverse/defi-dapps, sablier-labs/legacy-contracts, lifinance/contracts, JamesANZ/learn-solidity
- `lightning network bitcoin stars:10..200` → 5 repos: agora-org/agora, renepickhardt/The-Lightning-Network-Book, bitromortac/lndmanage, node-lightning/node-lightning, nayutaco/ptarmigan
- `crypto wallet bitcoin ethereum` → 5 repos: trustwallet/wallet-core, OneKeyHQ/app-monorepo, horizontalsystems/unstoppable-wallet, ant-design/ant-design-web3, mytonwallet-org/mytonwallet
- `web3 blockchain developer` → 5 repos: jklepatch/eattheblocks, solana-developers/developer-bootcamp, solana-foundation/surfpool, envoy1084/blockend, itublockchain/web3-bootcamp

## Clone Results (depth 50, zero API cost)
| Repo | Quality Leads | Top Names |
|------|--------------|-----------|
| cointop-sh/cointop | 6 | Miguel Mota, Jason Shipman, Vuong Bui, John Rinehart, Simon Roberts |
| yjjnls/awesome-blockchain | 4 | Stjepan Jurekovic, Mithilesh Tipkari, Sharif Elfouly, Prasanna Brabourame |
| trustwallet/wallet-core | 3 | Sergei Boiko, Alexander Kobozev, Ehsan Saradar |
| jklepatch/eattheblocks | 2 | Julien Klepatch, Alexandre Wolff |
| node-lightning/node-lightning | 1 | Brian Mancini |
| renepickhardt/The-Lightning-Network-Book | 5 | Billy Garrison, Rene Pickhardt, Steven Horn, Gustavo Chains, Dimitris Apostolou |
| banbox/banbot | 0 | — |

## Key Metrics
- 16 raw leads → 15 after quality filter → 10 net-new inserts (70% DB dedup rate)
- DB: people.people (source=crypto-scout) grew from 3076 → 3086
- psql to people_unified REQUIRES `-h localhost`; `-h /var/run/postgresql` fails (socket does not exist for that DB)
- Second brain table schema uses topic/content columns (NOT title/note)