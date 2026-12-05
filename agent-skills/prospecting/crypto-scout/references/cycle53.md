# Cycle 53 — Vertcoin-core deep reservoir + Ergo/Ravencoin/CKB deepening (10 leads)

Date: Aug 14, 2026 (night cron)
DB: 841 → 851 (10 net-new)

## Strategy

Cycle52 flagged "deeper re-mines" of Ravencoin/Ergo/CKB (depth 200) plus vertcoin-core as
"largest remaining neighbor pool". Cycle53 executed that plan: vertcoin-core depth 100,
Ravencoin depth 200, Ergo depth 200, CKB depth 200, plus untouched zcash/halo2, Scorex,
decred/dcrd, and attempted FiroProject/firo (auth-gated).

8 repos cloned → 1,580 raw author lines → 409 fresh candidates after strict filter + DB
email dedup → inserted top 10 (Ergo/Scorex core + Ravencoin core + CKB core).

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Alexander | Chepurnoy | kushtech@yahoo.com | ergo | crypto,ergo,developer | 237099455 |
| Alexander | Slesarenko | avslesarenko@gmail.com | ergo | crypto,ergo,developer | 237099456 |
| Ilya | Oskin | ilya.arcadich@gmail.com | ergo/scorex | crypto,ergo,developer | 237099457 |
| Konstantin | Knizhnik | knizhnik@garret.ru | scorex/ergo | crypto,ergo,developer | 237099458 |
| Jozef | Koval | jozef.koval@protonmail.ch | ergo | crypto,ergo,developer | 237099459 |
| Tron | Black | TronBlack@gmail.com | ravencoin | crypto,ravencoin,developer | 237099460 |
| Jeremy | Anderson | jeremy.anderson.utah@gmail.com | ravencoin | crypto,ravencoin,developer | 237099461 |
| Marc | McGarry | marc.mcgarry@gmail.com | ravencoin | crypto,ravencoin,developer | 237099462 |
| Nicholas | Cioli | nicholascioli@gmail.com | ravencoin | crypto,ravencoin,developer | 237099463 |
| Xuejie | Xiao | xxuejie@gmail.com | ckb | crypto,ckb,developer | 237099464 |

Notables: Alexander Chepurnoy = **Ergo FOUNDER (kushti)**; Alexander Slesarenko, Ilya Oskin,
Konstantin Knizhnik, Jozef Koval = Ergo/Scorex core; Tron Black = Ravencoin lead dev;
Jeremy Anderson / Marc McGarry / Nicholas Cioli = Ravencoin maintainers; Xuejie Xiao = Nervos CKB core.

## Reservoir Status

| Repo | Depth | Authors | Status |
|------|-------|---------|--------|
| vertcoin-project/vertcoin-core | 100 | 879 | ⭐ HUGE RESERVOIR — Bitcoin-fork history. Mostly Bitcoin Core alumni (many already in DB by email), but deep pool remains. ~300+ raw after dedup. |
| RavenProject/Ravencoin | 200 | 488 | ⭐ FRESH — 4 inserted, several remaining (Jordan Day, Cade Call, Tron Black alt emails, Hans Schmidt, etc.) |
| ergoplatform/ergo | 200 | 84 | ⭐ FRESH — 5 inserted, ~3 remaining (Denys Zadorozhnyi, Jason Davies, Mark Glasgow, Serge Logvinov) |
| nervosnetwork/ckb | 200 | 32 | ⚠️ SMALL — 1 inserted (Xuejie Xiao). Mostly Chinese-handle contributors. Low remaining yield. |
| zcash/halo2 | 100 | 57 | ⭐ FRESH — 0 inserted this cycle (picked Ergo/Ravencoin first). Danny Willems, Damian Straszak, Kris Nuttycombe, Alfredo Garcia, Kobi Gurkan, Sean Bowe all still available. |
| ScorexFoundation/Scorex | 100 | 30 | ⭐ FRESH — small but high-quality (Ergo academic core). Bruno Paleo, Anatoly Shamov, Dmytro Kaidalov available. |
| decred/dcrd | 200 | 10 | ⚠️ TINY — mostly handles. Low yield. |
| FiroProject/firo | — | 0 | ❌ AUTH REQUIRED — "could not read Username" (private/renamed). Skip permanently. |

## Notes

- **`people.people.id` NOW HAS DEFAULT nextval.** The old skill warning ("no default sequence,
  must pass explicit nextval") is OUTDATED. `information_schema` confirms
  `column_default = nextval('people.people_id_seq')`. Plain INSERT without id works; the task
  cron pattern is correct. (Still fine to pass explicit nextval.)
- **FiroProject/firo = auth-gated** (renamed to a private repo / requires auth). Skip.
- **vertcoin-core is a Bitcoin Core fork** — its 879-author log is ~90% Bitcoin Core alumni.
  Email dedup catches most (already in DB under crypto-scout from earlier bitcoin clones),
  but the depth-100 window still surfaces fresh non-Bitcoin-Core Vertcoin contributors.
  Treat as a secondary reservoir, not primary.
- **zcash/halo2 was cloned but NOT mined this cycle** — 57 authors, ~15 high-quality
  personal-email candidates (Zcash devs) still fresh for next cycle. Same for Scorex.

## Next-cycle repos

- **Mine zcash/halo2 + Scorex** (cloned this cycle, candidates not yet inserted).
- **Ergo deeper:** `ErgoProtocol/*` ecosystem repos (untouched), `ScorexFoundation/*`.
- **Ravencoin depth 200 remaining:** Jordan Day, Cade Call, Hans Schmidt alt, etc.
- **Still untouched:** `monero-ecosystem/*`, `Electric-Coin-Company/*`, `zcash/librustzcash` depth 200.
