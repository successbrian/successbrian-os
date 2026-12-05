# Cycle 65 (Aug 22, 2026) — Drain cycle-64 reserves

**Result: 75 net-new** (DB 1253 → 1328, emails 1229 → 1304).
- Drained `/tmp/cycle64_netnew_reserves.json` (81 candidates): 75 inserted, 6 skipped as garbage.
- 0 dup email, 0 dup name.

## Quality filters applied (new this cycle)
Skipped handle-as-surname garbage (6):
- `Kavinraj Github` (kavinraj.github@gmail.com), `Finn Physics` (ap25019@qmul.ac.uk),
  `Ludovico Academic`, `Pope Uni Pisa`, `Frozen Forest- Yea`, `Tounday Jules` (surname unclear).

Email-local-part name corrections (6):
- `Pau Pau` → Pau **Vendrell** (pauvendrellt)
- `Diallo Mamadou` → **Mamadou Diallo** (mamadcherifdiallo)
- `Colazzilli Stefano` → **Stefano Colazzilli** (stefano.colazzilli)
- `Stetchi Aigul` → **Aigul Stetchi** (Aigul is given name)
- `Léto Van` → Léto **Van Ruymbeke** (leto.van-ruymbeke)
- `Wei Sheng Chen` → first="Wei Sheng", last="Chen"

Also: NFC normalization (`Hưng Thái`, `Nathanaël`), title-casing lowercase (`jim temgoua` → Jim Temgoua).

## Cycle 66 recommendation
Reserve file now EMPTY. Pivot to fresh GitHub search.
- Angles (cycle-64 recs): `exotic option pricing` p3+, `local volatility` deeper,
  `swaption` p2+, `rough volatility` p2, `hull white` p3, `vasicek` p3, `short rate model` p3.
- Dead: `variance swap pricing` (p2 empty).
- Keep the garbage-surname skip filter (handle-recovery is leaking "Github"/"Physics"/"Academic" surnames).
