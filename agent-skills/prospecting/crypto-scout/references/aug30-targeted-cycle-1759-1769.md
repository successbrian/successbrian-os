# Aug 30, 2026 — Targeted Fresh Repo Cycle #2 (+10 leads, DB 1759→1769)

## Pipeline Stats

| Stage | Count |
|-------|-------|
| Target repos checked | 38 |
| Repos cloned successfully | 37 (1 404: `galacticcouncil/galacticcouncil`) |
| Raw valid candidates extracted | 1,418 |
| Cross-source email dedup (2,504,192 existing emails) | 775 (643 dupes removed) |
| Name collision check (ALL sources) | 492 (283 already-in-DB devs caught) |
| Name dedup within set | 461 |
| Leads selected (ProtonMail priority + alphabet diversity) | 10 |
| Independently verified via JOIN query | 10/10 |

**DB total crypto-scout: 1,759 → 1,769**

## Pre-flight
- Terminated 16 idle `successbrian` PG connections before starting batch inserts
- Email dedup query loaded 2,504,192 existing emails from all sources — completed without timeout
- Full log capture to `/tmp/cs_full_1788074416.log` (process.log pagination workaround)

## Repo Results (37/38 cloned)

### High-Yield Repos
| Repo | Authors | Valid Names | Ecosystem |
|------|---------|-------------|-----------|
| `bitcoinknots/bitcoin` | 1,063 | 704 | Bitcoin Core fork (highest single-repo yield — confirmed for 3rd consecutive cycle) |
| `bnb-chain/bsc` | 227 | 114 | BNB Chain |
| `hummingbot/hummingbot` | 212 | 106 | Trading bots |
| `lidofinance/lido-dao` | 66 | 42 | DeFi staking |
| `zcash/zcash` | 59 | 42 | Zcash privacy |
| `Algorand/go-algorand` | 74 | 64 | Algorand L1 |
| `paritytech/polkadot-sdk` | 39 | 26 | Polkadot/Substrate |
| `cosmwasm/cosmwasm` | 44 | 18 | Cosmos smart contracts |
| `neutron-org/neutron` | 62 | 20 | Cosmos Neutron |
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
| 278373950 | Julien Elbaz | elbywan@hotmail.com | {crypto, github, defi-dev} |
| 278373951 | Opeyemi Emmanuel | opeyemicharlese@gmail.com | {crypto, github, defi-dev} |
| 278373952 | Rob Fielding | rob@g17.co.nz | {crypto, github, defi-dev} |
| 278373953 | Anthony Fieroni | bvbfan@abv.bg | {crypto, github, defi-dev} |
| 278373954 | Ian Kelling | ian@iankelling.org | {crypto, github, defi-dev} |
| 278373955 | Eero Kelly | eero.kelly@dfinity.org | {crypto, github, defi-dev} |
| 278373956 | Valentin Pinkman | valentin.d.pinkman@hey.com | {crypto, github, defi-dev} |
| 278373957 | Carlos Pizarro | kr105@kr105.com | {crypto, github, defi-dev} |
| 278373958 | Marcin Zawiejski | dragmz@gmail.com | {crypto, github, defi-dev} |
| 278373959 | Pavel Zbitskiy | pavel@algorand.com | {crypto, github, defi-dev} |

## Notes
- No ProtonMail users surfaced this cycle (previous cycle had 3). All 10 tagged `defi-dev` as default ecosystem tag.
- 283 name collisions caught — mostly well-known Bitcoin/crypto devs already in DB (Pieter Wuille, Matt Corallo, Jameson Lopp, Vitalik, etc.)
- `bitcoinknots/bitcoin` at depth-150 continues to be the richest single reservoir — 1,063 authors, 704 valid names, zero rate-limited API calls. Confirmed for 3rd consecutive cycle.
- Full pipeline execution time: ~6 minutes. 37 repos cloned sequentially.
- This was the second targeted cycle on Aug 30 (first: 1749→1759, this: 1759→1769), both using the same repo bank.