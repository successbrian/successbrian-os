# Cycle 51 — Legacy/Privacy Re-mine (deeper depth) + new L1 reservoirs (10 leads)

Date: Aug 14, 2026
DB: 819 → 829 (10 net-new)

## Strategy

Cycle50 mapped the legacy-L1/privacy-coin reservoirs at depth 50. Cycle51 re-mined the same repos at
deeper depth (monero 200, dogecoin 100, dash 100) AND opened three NEW unmined reservoirs (Ravencoin,
Ergo, Nervos CKB) that were only flagged as "next-cycle" ideas in cycle50.

Cloned 8 repos, extracted 740 raw author lines → 220 first-pass candidates → 99 after strict filtering
→ 78 fresh after DB email-dedup. Inserted the top 10 by signal (privacy-coin core devs + maintainers).

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Jeffrey | Ryan | jeffreyryan@tutanota.com | monero | crypto,monero,developer | 237029381 |
| Ross | Nicoll | jrn@jrn.me.uk | dogecoin | crypto,dogecoin,developer | 237029382 |
| Cole | Munz | Munzzyy1@proton.me | monero | crypto,monero,developer | 237029383 |
| John | Boyd | john@coldnoise.net | zcash/librustzcash | crypto,zcash,developer | 237029384 |
| Nihal | Jere | nihal@nihaljere.xyz | monero | crypto,monero,developer | 237029385 |
| Kaz | Wesley | kaz@lambdaverse.org | dogecoin | crypto,dogecoin,developer | 237029386 |
| Marius | Kjrstad | mkjaerstad@protonmail.com | zcash | crypto,zcash,developer | 237029387 |
| Thane | Thomson | connect@thanethomson.com | tendermint | crypto,cosmos,developer | 237029388 |
| Bertrand | Jacquin | bertrand@jacquin.bzh | dogecoin+monero | crypto,developer | 237029389 |
| Alexander | Blair | snipa@jagtech.io | monero | crypto,monero,developer | 237029390 |

Notables: Jeffrey Ryan (jeffro256) = Monero core maintainer (Tutanota); Ross Nicoll = Dogecoin core
maintainer (jrn@jrn.me.uk, skip his @r3.com corporate + @dogecoin.com org emails); Thane Thomson =
Tendermint/Ignite; Alexander Blair (snipa) = Monero dev; John Boyd + Marius Kjrstad + Lukas Korba =
Zcash/librustzcash.

## Reservoir Status (this cycle's depths)

| Repo | Depth | Unique authors | Status |
|------|-------|---------------|--------|
| monero-project/monero | 200 | ~98 | ⭐ STILL FRESH — ~20 remaining. ~40% pseudonym load persists. |
| dogecoin/dogecoin | 100 | ~71 | ⭐ FRESH — ~15 remaining. |
| dashpay/dash | 100 | ~19 | ⚠️ LOW — ~4 remaining (Lil Claw/pasta+claw@dashboost.org = pseudonym, skip). |
| litecoin-project/litecoin | 50 | ~3 | ⚠️ LOW — David Burkett now IN DB (inserted between cycles). |
| RavenProject/Ravencoin | 100 | ~30 | ⭐ NEW RESERVOIR — unmined. Leads found but not all inserted: Cade Call, Ben Abraham, Corbin Fox, Jeremy Anderson, Marc McGarry, Nicholas Cioli, Tron Black, Jordan Day, Hans Schmidt. |
| ergoplatform/ergo | 100 | ~40 | ⭐ NEW RESERVOIR — unmined. Leads: Denys Zadorozhnyi, Robert Kornacki, Jason Davies, Konstantin Knizhnik, Jozef Koval. |
| nervosnetwork/ckb | 100 | ~25 | ⭐ NEW RESERVOIR — unmined. Leads: Quake Wang, plus more. |
| zcash/librustzcash | 100 | ~21 | ⭐ FRESH — ~8 remaining (John Boyd, Marius Kjrstad, Lukas Korba, Michal Fousek, Kris Nuttycombe). |

## Notes

- **Already in DB (do NOT re-add):** David Burkett (davidburkett38@gmail.com), Justin Berman
  (justinberman@protonmail.com), Micael Malta (mmicael@gmail.com), Michael Cho (michael@michaelcho.dev) —
  all inserted since cycle50. Howard Chu hyc@openldap.org = same person as hyc@symas.com (already in DB).
- **Multiple email variants per person:** Ross Nicoll (jrn@jrn.me.uk / rnicoll@rnicoll.name /
  ross.nicoll@r3.com / ross@dogecoin.com), Tadeas Moravec (tadeas@moravec.xyz / ted@tmoravec.com /
  ted@cryptosphere-systems.com), Jeffrey Ryan (jeffreyryan@tutanota.com / jeffro256@tutanota.com). Pick
  ONE personal email per person; corporate/org variants are noise.
- **Pseudonyms to keep skipping:** "Lil Claw"/pasta+claw@dashboost.org (Dash mascot), "Nym Seddon"
  unseddd@shh.xyz, "Seth For Privacy" seth@sethforprivacy.com (last name = handle; real person is Seth
  Simmons), "K3v1n Kur14k053".
- **Email dedup is the ONLY safe key** — confirmed again: 21 of 99 filtered candidates were already in
  DB by email. Name matching would have missed them (e.g. "Malta Micael" vs "Micael Malta").

## Next-cycle repos (untouched)

- **NEW reservoirs to mine deeper:** `RavenProject/Ravencoin` (30 authors), `ergoplatform/ergo` (40),
  `nervosnetwork/ckb` (25) — all opened this cycle, only a fraction inserted.
- **Deeper re-mines:** `monero-project/monero` depth 500 (largest reservoir), `dogecoin/dogecoin` depth 200.
- **Untouched legacy/privacy neighbors:** `zcash/halo2`, `Electric-Coin-Company/*`, `monero-ecosystem/*`,
  `KomodoPlatform/komodo`, `gridcoin-community/Gridcoin-Research`, `vertcoin-project/vertcoin-core`,
  `FiroProject/firo`, `PIVX-Project/PIVX`, `BeamMW/beam`, `grin` (mimblewimble).
- **Ergo ecosystem:** `ScorexFoundation/Scorex`, `ErgoProtocol/*`.
