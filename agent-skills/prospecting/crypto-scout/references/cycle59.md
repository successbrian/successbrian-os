# Cycle 59 — Finish ergo_core + librustzcash leftover pool (8 leads)

Date: Aug 17, 2026 (crypto-scout cron, 2nd run of day)
DB: 901 → 909 (8 net-new)

## Strategy

Executed cycle58's next-cycle plan step 1: finished the `ergoplatform/ergo` core leftover pool (7 named candidates) + the single `zcash/librustzcash` leftover (Lorenzo Ruiz Diaz). No new repos mined this cycle — pure leftover finish. All 8 candidates confirmed fresh via email point-lookup against people.emails before insert.

## Inserted (8 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Lorenzo | Ruiz Diaz | lorenzoruizdiaz2003@gmail.com | librustzcash | crypto,zcash,developer | 237844134 |
| Kostis | Karantias | kkarantias@gmail.com | ergo_core | crypto,ergo,developer | 237844139 |
| Marek | Mahut | marek.mahut@gmail.com | ergo_core | crypto,ergo,developer | 237844143 |
| Mark | Glasgow | markglasgow@gmail.com | ergo_core | crypto,ergo,developer | 237844146 |
| Serge | Logvinov | serge.logvinov@gmail.com | ergo_core | crypto,ergo,developer | 237844147 |
| Tim | Ling | tim.ling@gmail.com | ergo_core | crypto,ergo,developer | 237844148 |
| Victor | Mikheev | victor.mikheev@gmail.com | ergo_core | crypto,ergo,developer | 237844149 |
| William | Skinner | skinner89@gmail.com | ergo_core | crypto,ergo,developer | 237844150 |

## Reservoir Status

- `zcash/librustzcash` — DRAINED (all named candidates inserted).
- `ergoplatform/ergo` core (depth 200) — DRAINED (all 11 fresh candidates from cycle58 now inserted across cycles 58-59).
- `ScorexFoundation/Scorex` — DRAINED (cycle58).

## Insertion Technique Note

Used the CTE `INSERT ... RETURNING id` pattern (`WITH p AS (INSERT INTO people.people ... RETURNING id) INSERT INTO people.emails SELECT id ... FROM p`) in a single `psql -f` file. This is cleaner than the SELECT-by-name pattern because it:
1. Captures the freshly-inserted person id atomically (no name-collision risk — "Mark Glasgow"/"Tim Ling"/"William Skinner" all have dozens of same-name people in the DB from other sources, so SELECT-by-name alone would grab the wrong id).
2. Runs person+email insert as one statement (no dangling person rows if email insert fails).

Recommended as the default pattern going forward for batch cycles.

## Next-cycle repos

- **ergo_core deeper**: re-mine depth 300/500 for the long tail (depth 200 surface pool exhausted).
- **woodser/monero-ts upstream** (from cycle57 notes — untested).
- **Ergo ecosystem**: `ergoplatform/scala-lib` or `ergoplatform/ergo-wallet` if public.
- **New ecosystem opening needed** — ergo/zcash pools now drained. Candidates: Aptos Move modules, cross-chain protocols, or a fresh L1 (e.g. `sui`, `aptos` adjacent apps, `ton-blockchain/ton` deeper).
