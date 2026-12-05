# Aug 29 Enhanced Crypto Scout Cycle — DB 1729→1739

## Cycle Summary
- **Script:** `/tmp/cs_enhanced_cycle.py` (enhanced copy of `scripts/crypto_scout_targeted_cycle.py`)
- **Date:** Aug 29, 2026
- **Repos checked:** 38
- **Repos cloned:** 37 (1 skipped: `galacticcouncil/galacticcouncil` — 404)
- **New leads:** 10 (DB crypto-scout: 1729 → 1739)
- **Duration:** 387.1s (clone phase)

## Two Fixes Applied
1. **`-L` redirect fix in `check_repo_public()`** — added `-L` (follow redirects) to curl command
2. **12 new verified public repos** added to REPOS list

## Full Clone Results
| Repo | Authors | Valid Names | Notes |
|------|---------|-------------|-------|
| hummingbot/hummingbot | 212 | 106 | |
| stellar/stellar-core | 16 | 9 | |
| near/nearcore | 11 | 9 | |
| askmike/gekko | 71 | 45 | |
| balancer/balancer-v2-monorepo | 12 | 10 | |
| pancakeswap/pancake-swap-core | 5 | 3 | |
| liquity/dev | 14 | 6 | |
| irnb/irnb | 2 | 1 | |
| bnb-chain/bsc | 227 | 114 | Rich remaining pool |
| 0xProject/protocol | 7 | 5 | |
| aptos-labs/aptos-core | 14 | 11 | |
| zcash/zcash | 59 | 42 | |
| cosmos/gaia | 12 | 9 | |
| lidofinance/lido-dao | 66 | 42 | NOT private (contrary to prior notes) |
| scroll-tech/scroll | 8 | 5 | |
| starkware-libs/starkgate-contracts | 1 | 0 | Cloned, 0 valid emails |
| curvefi/curve-contract | 10 | 5 | |
| consensys/evm-dafny | 7 | 2 | |
| consensys/surya | 17 | 7 | NOT private (contrary to prior notes) |
| aave/aave-v3-core | 19 | 12 | |
| celestiaorg/celestia-app | 5 | 4 | |
| sei-protocol/sei-chain | 10 | 5 | |
| strangelove-ventures/horcrux | 11 | 8 | |
| cosmwasm/cosmwasm | 44 | 18 | |
| neutron-org/neutron | 62 | 20 | |
| paritytech/polkadot-sdk | 38 | 25 | NEW |
| polkadot-js/apps | 20 | 13 | NEW |
| trustwallet/wallet-core | 11 | 7 | NEW |
| cardano-foundation/cardano-wallet | 10 | 9 | NEW |
| zondax/ledger-cosmos | 14 | 13 | NEW |
| Algorand/go-algorand | 74 | 64 | NEW |
| LedgerHQ/ledgerjs | 22 | 16 | NEW |
| bitcoinknots/bitcoin | 1063 | 704 | NEW — highest single-repo yield |
| dfinity/ic | 9 | 8 | NEW |
| argotorg/solidity | 24 | 15 | NEW (redirect from ethereum/solidity) |
| IntersectMBO/cardano-node | 54 | 40 | NEW (redirect from input-network-hk/cardano-node) |
| XRPLF/xrpl.js | 9 | 5 | NEW (redirect from ripple/ripple-lib) |

## Dedup Pipeline
| Stage | Count |
|-------|-------|
| Raw candidates | 1,417 |
| Existing emails loaded | 2,502,431 |
| After email dedup | 805 |
| After intra-set dedup | 795 |
| After name collision check | 513 |
| After name dedup within set | 481 |

## Selected Leads (10/10 verified)
| ID | Name | Email | Tags |
|-----|------|-------|------|
| 277818413 | Dathon Ohm | dathonohm@proton.me | crypto,github,privacy-conscious |
| 277818414 | Claudio Raimondi | claudio.raimondi@pm.me | crypto,github,privacy-conscious |
| 277818415 | Orange Group | omg21btc@proton.me | crypto,github,privacy-conscious |
| 277818416 | Or Aharonee | or.aharonee@algorand.com | crypto,github,defi-dev |
| 277818417 | Daniel Aleksandersen | code@daniel.priv.no | crypto,github,defi-dev |
| 277818418 | Federico Faggiano | federico.sk@katamail.com | crypto,github,defi-dev |
| 277818419 | vhf felder | victorfelder@gmail.com | crypto,github,defi-dev |
| 277818420 | Joel Kaartinen | jkaartinen@iki.fi | crypto,github,defi-dev |
| 277818421 | Tobias Kaderle | tobias.kaderle@dynatrace.com | crypto,github,defi-dev |
| 277818422 | Pierugo Pace | pierugo.pace@dfinity.org | crypto,github,defi-dev |

## Key Learnings
- **Redirect trap confirmed:** `curl` without `-L` treats 301 as "not found". GitHub issues 301 on renamed repos (ethereum/solidity → argotorg/solidity, input-network-hk/cardano-node → IntersectMBO/cardano-node, ripple/ripple-lib → XRPLF/xrpl.js). Fix: add `-L`.
- **bitcoinknots/bitcoin is a goldmine:** 1,063 authors, 704 valid names. Bitcoin Core fork with a completely different contributor base from upstream. Should be a standard target going forward.
- **lidofinance/lido-dao, consensys/surya NOT private:** Contrary to Aug 29 claims, both still clone successfully. The "now private" notes were incorrect — likely caused by the redirect trap or transient errors in the prior run.
- **2.5M existing emails:** Cross-source dedup against all sources is critical. Loaded 2,502,431 emails from all sources (not just crypto-scout).