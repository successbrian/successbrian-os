# Cycle 50 — Privacy Coins + Legacy L1 Breakthrough (10 leads)

Date: Aug 14, 2026
DB: 809 → 819 (10 net-new)

## Strategy

49 prior cycles had mapped Bitcoin/Ethereum/Solana/Cosmos/Polkadot/DeFi exhaustively but **never touched
legacy L1s or privacy coins**. These are the "obvious Tier-1 protocols" sitting in plain sight (same lesson
as Maker in cycle23). Cloned 14 repos at `--depth 50`, extracted 6,286 raw author lines, filtered to 73
net-new candidates, inserted the top 10.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Hayden | Adams | haydenzadams@gmail.com | pancakeswap-core | crypto,defi,founder | 236990310 |
| Rusty | Russell | rusty@rustcorp.com.au | ElementsProject-lightning | crypto,lightning,developer | 236990311 |
| Jack | Grigg | thestr4d@gmail.com | zcash | crypto,zcash,developer | 236990312 |
| Daira-Emma | Hopwood | daira@jacaranda.org | zcash | crypto,zcash,developer | 236990313 |
| Taylor | Hornby | taylor@defuse.ca | zcash | crypto,zcash,security | 236990314 |
| Howard | Chu | hyc@symas.com | monero | crypto,monero,developer | 236990315 |
| Lee | Clagett | code@leeclagett.com | monero | crypto,monero,developer | 236990316 |
| James | Hilliard | james.hilliard1@gmail.com | dogecoin | crypto,bitcoin,developer | 236990317 |
| Callum | Waters | cmwaters19@gmail.com | tendermint | crypto,cosmos,developer | 236990318 |
| Dusan | Klinec | dusan.klinec@gmail.com | monero | crypto,monero,security | 236990319 |

Notables: Hayden Adams = Uniswap founder; Rusty Russell = c-lightning (Blockstream CLN) creator + Linux kernel
dev; Jack Grigg (str4d) / Daira-Emma Hopwood / Taylor Hornby = Zcash core; Howard Chu (LMDB/Monero), Lee Clagett
(vtnerd), Dusan Klinec = Monero; James Hilliard = Bitcoin Core; Callum Waters = Tendermint/Ignite.

## Reservoir Status (depth 50)

| Repo | Unique authors | Status |
|------|---------------|--------|
| monero-project/monero | 98 | ⭐ FRESH — ~30+ remaining (heavy pseudonym load: 0xFFFC, binaryFate, erciccione) |
| dogecoin/dogecoin | 71 | ⭐ FRESH — ~20 remaining |
| algorand/go-algorand | 33 | ⭐ FRESH — ~15 remaining (many @algorand.com corporate) |
| zcash/zcash | 21 | ⭐ FRESH — ~8 remaining |
| dashpay/dash | 19 | ⭐ FRESH — ~6 remaining |
| celo-org/celo-blockchain | 8 | ⭐ FRESH — ~3 remaining (@clabs.co corporate mix) |
| ElementsProject/lightning | 8 | LOW — mostly existing/noreply |
| dydxprotocol/v4-chain | 6 | LOW |
| pancakeswap/pancake-swap-core | 6 | LOW |
| decred/dcrd | 4 | LOW (Dave Collins, David Hill, Jonathan Zeppettini inserted? davec/dhill/jz likely elsewhere) |
| litecoin-project/litecoin | 3 | LOW (David Burkett MWEB lead = davidburkett38@gmail.com, still uninserted — grab next cycle) |
| tendermint/tendermint | 3 | LOW (Callum Waters inserted) |
| sushiswap/sushiswap | 2 | LOW |
| ACINQ/eclair | 0 | ❌ DEAD — depth 50 = 100% users.noreply (PR squash commits) |
| 1inch/contracts | — | ❌ auth-gated ("could not read Username") |

## Uninserted high-value candidates (grab next cycle)

- David Burkett (Litecoin MWEB lead) — davidburkett38@gmail.com
- Justin Berman (Monero core) — justinberman@protonmail.com
- Jeffrey Ryan (Monero) — jeffreyryan@tutanota.com
- Marius Kjrstad (Zcash) — mkjaerstad@protonmail.com
- Ross Nicoll (Dogecoin maintainer) — jrn@jrn.me.uk
- Cole Munz (Monero) — Munzzyy1@proton.me
- John Boyd (Zcash) — john@coldnoise.net
- Michael Cho (Monero) — michael@michaelcho.dev
- Nihal Jere (Monero) — nihal@nihaljere.xyz
- Kaz Wesley (Dogecoin) — kaz@lambdaverse.org
- Micael Malta (Dogecoin) — mmicael@gmail.com
- Thane Thomson (Tendermint) — connect@thanethomson.com

## Lessons

1. **Name-dedup false-positive flood (CRITICAL):** Common names collided with hundreds of unrelated
   fec_donor/msv_relative/obituary records. "Howard Chu" matched 100+ FEC donors; "James Hilliard", "Rusty
   Russell", "Hayden Adams", "Lee Clagett" all collided too. These are DIFFERENT people. **Email dedup is the
   ONLY safe key.** Never skip a lead because a name matches a non-crypto-scout source.
2. **ACINQ/eclair dead at shallow depth:** eclair merges PRs via squash → all commit emails are
   `users.noreply.github.com`. Needs `--unshallow` + `--author` filtering to yield anything, or skip entirely.
3. **Monero = highest pseudonym density of any repo mined.** ~40% of authors are handles (0xFFFC, binaryFate,
   erciccione, ComputeryPony). Real-name + personal-email filter is mandatory; don't waste time on handle recovery here.
4. **Privacy coins use privacy emails:** ProtonMail/Tutanota/disroot/i2pmail/i2pmail.org domains are common.
   `i2pmail.org` (Offshore Monero) is a pseudonym/anonymity service — skip.
5. **Algorand has heavy corporate mix** (@algorand.com, @algorand.foundation) but also real personal devs
   (giuliop@gmail.com, jdtzmn@gmail.com, dragmz@gmail.com, ludko2@gmail.com).

## Next-cycle repos (untouched legacy/privacy + neighbors)

- `monero-project/monero` deeper (depth 200) — the largest fresh reservoir
- `dogecoin/dogecoin` (depth 100)
- `decred/dcrd` deeper (btcd fork, small)
- `zcash/librustzcash`, `zcash/halo2`, `Electric-Coin-Company/*`
- `dashpay/dash` depth 100
- `algorand/go-algorand` depth 100 (corporate filter + handle recovery)
- `celo-org/celo-blockchain` depth 100
- `litecoin-project/litecoin` (grab David Burkett)
- `monero-ecosystem/*` (Monero ecosystem org repos)
- `bitcoinjs/bitcoinjs-lib`, `btcpayserver/btcpayserver` (re-mine if needed)
- Other unmined legacy coins: `RavenProject/Ravencoin`, `KomodoPlatform/komodo`, `ergoplatform/ergo`, `nervosnetwork/ckb`
