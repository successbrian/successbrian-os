# Cycle 55 — librustzcash/scorex/halo2 remaining pool (10 leads)

Date: Aug 14, 2026 (crypto-scout cron)
DB: 861 → 871 (10 net-new)

## Strategy

Executed cycle54's "next-cycle" plan: re-cloned `zcash/librustzcash` (depth 200),
`ScorexFoundation/Scorex` (depth 100), `zcash/halo2` (depth 100) fresh, plus tried
`Electric-Coin-Company/zcash-stack` (clone succeeded but empty/no author history).
4 repos → ~150 raw author lines → 29 fresh candidates after DB email+name dedup → inserted top 10.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Dev | Ojha | dojha@berkeley.edu | zcash/librustzcash | crypto,cosmos,defi,developer | 237172244 |
| Chih-Cheng | Liang | chihchengliang@gmail.com | zcash/halo2 | crypto,ethereum,developer | 237172245 |
| Nalin | Bhardwaj | nalinbhardwaj@nibnalin.me | zcash/halo2 | crypto,ethereum,developer | 237172246 |
| Simon | Masson | simon.masson@yahoo.fr | zcash/halo2 | crypto,zcash,developer | 237172247 |
| Tal | Derei | talderei99@gmail.com | zcash/halo2 | crypto,zcash,developer | 237172248 |
| Adam | Tucker | adamleetucker@outlook.com | zcash/librustzcash | crypto,zcash,developer | 237172249 |
| Arya | Solhi | aryasolhi@gmail.com | zcash/librustzcash | crypto,zcash,developer | 237172250 |
| Ezequiel | Postan | ezequiel_postan@hotmail.com | ScorexFoundation/Scorex | crypto,ergo,developer | 237172251 |
| Thomas | Droxler | thomas.droxler@gmail.com | ScorexFoundation/Scorex | crypto,ergo,developer | 237172252 |
| Denys | Zadorozhnyi | denys@zadorozhnyi.com | ScorexFoundation/Scorex | crypto,ergo,developer | 237172253 |

Notables: Dev Ojha = **Osmosis co-founder** (dojha@berkeley.edu); Chih-Cheng Liang =
Ethereum dev (Uniswap/EF); Nalin Bhardwaj = ZK dev (zkEmail); Arya Solhi recovered via
handle-to-name (handle "arya2" → aryasolhi@gmail.com).

## Reservoir Status (remaining fresh candidates)

| Repo | Status |
|------|--------|
| zcash/librustzcash | ~8 remaining: Dario Capecchi, Eric Tu, Gustavo Valverde, Lorenzo Ruiz Diaz, Onyeka Obi, Schell Carl Scivally, Varun Doshi, Zoltan Fulop + Andrew Arnott, Emerson Hall, Julian Abraham, Michal Fousek |
| ScorexFoundation/Scorex | ~4 remaining: Dmytro Kaidalov, James Aman, Mike Aksarin, Victor Mikheev |
| zcash/halo2 | ~1 remaining: Terrell Russell (terrellrussell@gmail.com) + handle-only (han0110/Ting-Han, parazyd) |
| Electric-Coin-Company/zcash-stack | EMPTY — clone ok, no author history |

## Dedup catches (filtered by email/name, already in DB)

John Boyd (john@coldnoise.net), Alexander Slesarenko (avslesarenko@gmail.com),
Ilya Oskin (ilya.arcadich@gmail.com), Konstantin Knizhnik (knizhnik@garret.ru).

## Next-cycle repos

- **Finish librustzcash/scorex/halo2 leftovers** (~13 named candidates still fresh).
- **Electric-Coin-Company org** — `zcash-stack` empty; try other ECC org repos (`zcash/orchard`, `zcash/sapling-crypto`).
- **Untouched orgs:** `monero-ecosystem/*`, `ErgoProtocol/*` (ergoplatform org API returned empty — try `ErgoProtocol` org name).
