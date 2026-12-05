# Cycle 52 — Untouched legacy/privacy neighbors + deeper re-mines (12 leads)

Date: Aug 14, 2026 (evening)
DB: 829 → 841 (12 net-new)

## Strategy

Cycle51 opened Ravencoin/Ergo/Nervos-CKB and re-mined monero/dogecoin/dash. Cycle52 went WIDER:
cloned the untouched legacy/privacy neighbors (Komodo, Gridcoin, Vertcoin, PIVX, Beam, Grin) at
depth 100 AND re-mined monero (depth 500) + dogecoin (depth 200). 12 repos, 2,304 raw author lines
→ 594 candidates after strict filter + scout-email dedup → inserted top 12 by signal.

## ⚠️ Correction to cycle51's "already in DB" note

Cycle51 claimed David Burkett, Justin Berman, and Micael Malta were "already in DB" — **they were
NOT.** Point-lookup on people.emails returned empty for all three (and for `jaejoon@gmail.com`,
`john.tromp@gmail.com`, `robk@tuta.io`, etc.). Only `michael@michaelcho.dev` (Michael Cho) was in
DB, under `credit-scout` source. **Lesson: the "already in DB" notes in cycle logs are aspirational
memory, not ground truth — always point-lookup emails before skipping.** These three were among the
highest-value fresh leads this cycle.

## Inserted (12 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| David | Burkett | davidburkett38@gmail.com | grin | crypto,grin,developer | 237061614 |
| Justin | Berman | justinberman@protonmail.com | monero | crypto,monero,developer | 237061615 |
| Micael | Malta | mmicael@gmail.com | dogecoin | crypto,dogecoin,developer | 237061616 |
| John | Tromp | john.tromp@gmail.com | grin | crypto,grin,developer | 237061617 |
| Robert | Kornacki | robk@tuta.io | ergo | crypto,ergo,developer | 237061618 |
| Quake | Wang | quake.wang@gmail.com | ckb | crypto,ckb,developer | 237061619 |
| Hans | Schmidt | hans_schm1dt@protonmail.com | ravencoin | crypto,ravencoin,developer | 237061620 |
| Jimmy | Song | jaejoon@gmail.com | vertcoin | crypto,bitcoin,influencer | 237061621 |
| Corbin | Fox | corbin.fox@gmail.com | ravencoin | crypto,ravencoin,developer | 237061622 |
| Ben | Abraham | ben.d.abraham@gmail.com | ravencoin | crypto,ravencoin,developer | 237061623 |
| Kadan | Stadelmann | ca333@keemail.me | komodo | crypto,komodo,developer | 237061624 |
| Alexander | Block | ablock84@gmail.com | pivx | crypto,dash,developer | 237061625 |

Notables: David Burkett = Litecoin MWEB lead + Grin dev (was flagged "grab" since cycle50); Justin
Berman = Monero core; John Tromp = Cuckoo Cycle / MimbleWimble inventor; Robert Kornacki = Ergo head
of R&D; Quake Wang = Nervos CKB core; Kadan Stadelmann = Komodo CTO (keemail.me privacy domain);
Alexander Block (codablock) = Dash lead maintainer; Jimmy Song = Bitcoin author/educator.

## Reservoir Status (this cycle)

| Repo | Depth | Status |
|------|-------|--------|
| RavenProject/Ravencoin | 100 | ⭐ FRESH — 3 inserted, ~6 remaining (Jeremy Anderson, Marc McGarry, Nicholas Cioli, Jordan Day, Tron Black, Cade Call) |
| ergoplatform/ergo | 100 | ⭐ FRESH — 1 inserted, ~8 remaining (Alexander Slesarenko, Ilya Oskin, Jozef Koval, Konstantin Knizhnik, Mark Glasgow, Denys Zadorozhnyi) |
| nervosnetwork/ckb | 100 | ⭐ FRESH — 1 inserted, ~5 remaining |
| mimblewimble/grin | 100 | ⭐ FRESH — 2 inserted (skip "Antioch Peverell" = pseudonym). ~3 remaining |
| monero-project/monero | 500 | ⭐ STILL FRESH — 1 inserted, ~10 remaining (depth 500 opened deep layer) |
| dogecoin/dogecoin | 200 | ⭐ FRESH — 1 inserted, ~8 remaining |
| KomodoPlatform/komodo | 100 | ⭐ FRESH — 1 inserted, ~6 remaining (Alfredo Garcia, Jane Mercer/radix42, Anton Lysakov, etc.) |
| PIVX-Project/PIVX | 100 | ⭐ FRESH — 1 inserted, ~4 remaining (Alessandro Rezzi, Duddino Gatto) |
| vertcoin-project/vertcoin-core | 100 | ⭐ FRESH — 1 inserted (Jimmy Song), ~20 remaining (largest untouched neighbor) |
| BeamMW/beam | 100 | LOW — few real-name personal emails (mostly corporate/beam.mw) |
| gridcoin-community/Gridcoin-Research | 100 | LOW — small pool |

## Pseudonyms / noise to keep skipping

- "Antioch Peverell" (tapeverell@protonmail.com) — Grin lead's pseudonym (Harry Potter ref)
- "Bitcoin Error Log" (bitcoinerrorlog@gmail.com), "Block Mechanic" (blockmecha@gmail.com),
  "Mr. Me0w" (mrme0w@protonmail.ch), "K3v1n Kur14k053", "Javier Smooth", "Ashley Perpetual",
  "Ernest Hemingway" (coomni120@gmail.com) — obvious handles/meme names
- "Howard Chu" appears as `highlandsun@gmail.com` (alt email, same person as hyc@symas.com in DB)

## Next-cycle repos (untouched)

- **Deeper re-mines:** `vertcoin-project/vertcoin-core` (largest remaining neighbor pool),
  `RavenProject/Ravencoin` depth 200, `ergoplatform/ergo` depth 200, `nervosnetwork/ckb` depth 200
- **Still untouched:** `zcash/halo2`, `Electric-Coin-Company/*`, `monero-ecosystem/*`,
  `ScorexFoundation/Scorex`, `ErgoProtocol/*`, `FiroProject/firo` (not cloned this cycle),
  `decred/dcrd` deeper, `KomodoPlatform/*` ecosystem repos
- **Beam/Gridcoin/Firo/PIVX** all low-yield → only re-visit if nothing better.
