# Aug 30, 2026 — Targeted Fresh Repo Cycle (+10 leads, DB 1749→1759)

## Pipeline Stats

| Stage | Count |
|-------|-------|
| Target repos checked | 38 |
| Repos cloned successfully | 37 (1 404: `galacticcouncil/galacticcouncil`) |
| Raw valid candidates extracted | 1,418 |
| Cross-source email dedup (2,504,192 existing emails) | 775 (633 dupes removed) |
| Name collision check (ALL sources) | 492 (283 already-in-DB devs caught) |
| Name dedup within set | 461 |
| Leads selected (ProtonMail priority + alphabet diversity) | 10 |
| Independently verified via JOIN query | 10/10 |

**DB total crypto-scout: 1,749 → 1,759**

## Pre-flight
- Terminated 13 idle `successbrian` PG connections before starting batch inserts
- Email dedup query loaded 2,504,192 existing emails from all sources — completed without timeout (180s extended timeout)

## Repo Results (37/38 cloned)

### High-Yield Repos
| Repo | Authors | Valid Names | Ecosystem |
|------|---------|-------------|-----------|
| `bitcoinknots/bitcoin` | 1,063 | 704 | Bitcoin Core fork (highest single-repo yield — confirmed for 2nd cycle) |
| `bnb-chain/bsc` | 227 | 114 | BNB Chain |
| `hummingbot/hummingbot` | 212 | 106 | Trading bots |
| `Algorand/go-algorand` | 74 | 64 | Algorand L1 |
| `paritytech/polkadot-sdk` | 39 | 26 | Polkadot/Substrate |
| `cosmwasm/cosmwasm` | 44 | 18 | Cosmos smart contracts |
| `neutron-org/neutron` | 62 | 20 | Cosmos Neutron |
| `lidofinance/lido-dao` | 66 | 42 | DeFi staking |
| `zcash/zcash` | 59 | 42 | Zcash privacy |
| `stellar/stellar-core` | 16 | 9 | Stellar |

### Low-Yield / Marginal (still useful)
| Repo | Authors | Valid Names |
|------|---------|-------------|
| `starkware-libs/starkgate-contracts` | 1 | 0 |
| `consensys/evm-dafny` | 7 | 2 |
| `dfinity/ic` | 9 | 8 |
| `irnb/irnb` | 2 | 1 |
| `pancakeswap/pancake-swap-core` | 5 | 3 |

### Confirmed 404 (truly gone, not a redirect trap)
- `galacticcouncil/galacticcouncil` — returns 404, confirmed dead

## Selected 10 Leads

| ID | Name | Email | Tags |
|----|------|-------|------|
| 278367834 | Will Ayd | william.ayd@icloud.com | {crypto, github, defi-dev} |
| 278367835 | Daniel Edgecumbe | esotericnonsense@danedgecumbe.com | {crypto, github, defi-dev} |
| 278367836 | Carlo Ferraris | github@cafxx.strayorange.com | {crypto, github, defi-dev} |
| 278367837 | Jacob Fickes | jacobpfickes@gmail.com | {crypto, github, defi-dev} |
| 278367838 | Sergey Kazenyuk | kazenyuk@gmail.com | {crypto, github, defi-dev} |
| 278367839 | Travin Keith | travin@travinkeith.com | {crypto, github, defi-dev} |
| 278367840 | Dmitry Petukhov | dp@simplexum.com | {crypto, github, defi-dev} |
| 278367841 | Paweł Pierścionek | ppierscionek@gmail.com | {crypto, github, defi-dev} (NFKD) |
| 278367842 | Michał Zabielski | zabielski.michal@gmail.com | {crypto, github, defi-dev} (NFKD) |
| 278367843 | Thomas Zander | thomas@thomaszander.se | {crypto, github, defi-dev} |

## Notes
- No ProtonMail users surfaced this cycle (last cycle had 3). All 10 tagged `defi-dev` as default ecosystem tag.
- NFKD normalization confirmed working: Paweł→Pawel, Michał→Michal, Léo→Leo (in dedup names).
- Parenthetical name parsing confirmed: Carlo Alberto Ferraris (full name from commit).
- 283 name collisions caught — mostly well-known Bitcoin/crypto devs already in DB (Pieter Wuille, Matt Corallo, Jameson Lopp, Vitalik, etc.)
- `bitcoinknots/bitcoin` at depth-150 continues to be the richest single reservoir — 1,063 authors, 704 valid names, zero rate-limited API calls.
