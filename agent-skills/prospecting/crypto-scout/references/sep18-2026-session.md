# Sep 18, 2026 Crypto Scout Session

## Context
GitHub Search API rate-exhausted (0/60). All social platforms dead (Reddit 403, Twitter 401, YouTube saturated). Used zero-API direct clone technique across 5 waves, 20 repos.

## Platform Status (confirmed permanent)
- Reddit: ❌ DEAD (403 permanent)
- Twitter/X: ❌ DEAD (401 permanent)  
- YouTube: ❌ SATURATED (no net-new after 15+ checks)
- **ONLY working method: GitHub direct clone + git log email extraction**

## Wave Methodology
When core crypto repos saturate (>95% DB-hit), run **sequential waves** targeting different repo categories. Each wave = 5-8 repos from ONE category. Skip repos that 404 immediately (saves ~30s each).

## Wave Results

| Wave | Category | Repos Targeted | New Leads | Notes |
|------|----------|---------------|-----------|-------|
| 1 | Core DeFi + Hardware wallets | besu, trezor, OneKey, rotki, trustwallet, celo | 2 | Sally Macfarlane, Zhang Yan |
| 2 | DAO/NFT | decentraland/decentraland | 1 | Sebastián Di Lauro |
| 3 | Quant/Trading + Big Crypto | RobinhoodBot, bitcoin, go-ethereum | 1 | 1 garbage deleted (Eval Exec) |
| 4 | Web3 Infrastructure | ethereumjs-vm | 1 | Ronan Sandford |
| 5 | Gaming/Metaverse | decentraland/unity-renderer | 5 | **Highest-yield single repo** — Decentraland team |

**Total: 9 inserts, 8 quality leads (1 garbage deleted)**

## Key Findings

1. **Decentraland/unity-renderer was the highest-yield repo** — 5 fresh leads from one repo. Decentraland team has different contributors from core DeFi. Use when saturation hits.

2. **Many repos 404** (snapshot, safe-contracts, lens-protocol, opensea/seaport, makerdao, nomic-ai, keplr-wallet, thirdweb, animoca, bitmaker-labs, coinlyft) — always skip immediately, don't waste time on failed clones.

3. **Quant/trading repos** (czielinski/portfolioopt, deepfolio, PyWaves/BlackBot, kelvinau/crypto-arbitrage) were high DB-hit (0 net-new) but RobinhoodBot had 3 leads already in DB (good existing leads to verify).

4. **bitcoin/bitcoin at depth 50** yielded 6989 raw contacts but only 1 candidate (garbage "Eval Exec"). Massive repo, nearly fully saturated at depth 50.

5. **Scam filter caught garbage**: "Eval Exec" <execvy@gmail.com> from bitcoin/bitcoin — company name/pseudonym used as git author name. Already caught by BAD_GIT_NAMES filter. Delete via FK cascade (emails → people).

6. **Zhang Yan** (2000z1013y@gmail.com) — email local-part doesn't match git author name. Flagged for review but already enriched by pipeline.

7. **Adjacent category escalation WORKS**: Quant/trading → Web3 infra → Gaming/metaverse progressively found fresher contributors. Each category shift found leads the previous didn't.

8. **Depth 50 is the sweet spot** when API exhausted — balances clone speed vs contributor coverage.

## Repos That Yielded Fresh Leads
- `hyperledger/besu` — enterprise Ethereum (1 fresh)
- `OneKeyHQ/app-monorepo` — wallet infrastructure (1 fresh)
- `decentraland/decentraland` — metaverse platform (1 fresh)
- `ethereumjs/ethereumjs-vm` — EVM implementation (1 fresh)
- `decentraland/unity-renderer` — **5 fresh** (highest yield)

## Repos That Were Saturated (0 net-new)
- trezor/trezor-firmware, rotki/rotki, trustwallet/wallet-core, celo-org/celo-blockchain, czielinski/portfolioopt, jialuechen/deepfolio, PyWaves/BlackBot, kelvinau/crypto-arbitrage, graphprotocol/graph-node, ethereum/go-ethereum

## Repos That 404'd
- pillarwallet/pillar, snapshot/snapshot, safe/safe-contracts, lens-protocol/lens-contracts, opensea/seaport, jenslindgaard/nft-storage, duneanalytics/dune-shared, coinbase/coinbase-merchant-tools, nomic-ai/antchain, makerdao/maker-contracts, bitmaker-labs/nh-token, thirdweb/thirdweb, CoinLyft/learn
