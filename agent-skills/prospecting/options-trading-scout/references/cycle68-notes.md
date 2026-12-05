# Cycle 68 (Aug 24, 2026) — Fresh GitHub search (covered-call/wheel + quant frontier)

**Result: 16 net-new** (DB 1370 → 1386, emails 1346 → 1362).

Fresh GitHub API search (8 angles: `local volatility dupire`, `swaption pricing`,
`rough volatility`, `hull white model`, `vasicek model`, `exotic option pricing`,
`covered call options`, `wheel strategy options`) → 89 unique repos → 63 cloned
(`--depth 100`) → 16 net-new inserted. Zero dup on insert (all pre-deduped via
batch `email IN()` against full `people.emails`).

## Key finding: niche is HEAVILY mined — even brand-new repos are dup-by-email
~70% of candidates were already in DB. Fresh repos with new owner handles (e.g.
`souleymaneouatt33`, `avdhootgolekar`, `marcogretter` = Marco Gretter) were already
inserted by prior cycles. The ENSTA-Paris pool (Léto Van Ruymbeke, Nathanaël
Seropian) is a recurring dup source.

## New productive angle this cycle
`covered call options` + `wheel strategy options` search queries surfaced fresh
personal/retail repos (stonkbro, options-monitor, covered-call-copilot, CycleIQ,
Option-Wheel, pmcc_backtest_ruby, Wheelhouse) — directly on-target for the
covered-call/wheel demographic. These gave several net-new (Dennis Khan, Nathaniel
Knapp, Xiaohua Hou, Ali Muqeem, Sylas Stacy). Rotate these two retail angles each
cycle alongside the quant frontier.

## Name recoveries (handle/email → full name)
- Ahmer Nadeem ← `ahmer-cpu` + `ahmernadeem07@gmail.com`
- Hector Xin ← `Hector-Xin` + `dx2256@columbia.edu`
- Alejandro Soto Franco ← profile-confirmed `alejandro-soto-franco`
- William O'Connell ← `WilliamO-C` + `woconnel@uwaterloo.ca` (moderate confidence)
- Sylas Stacy ← `sylasstacy` + `sylascstacy@gmail.com`
- Ali Muqeem ← profile `alimuqeem` + `ali9000i@gmail.com`
- Deepak Garrepalli ← `deepakgarrepalli1998` + matching email
- Ludovico Luce ← profile `Ludovico Luce, PhD` + `ludovico.academic@gmail.com`

## Skipped (ambiguous / no last name / noreply)
- Kavin Raj — profile shows single token `Kavinraj` (ambiguous split), skip
- Efe (`Efeokou`) — profile name `Efe` single token, no clear surname
- Francisco (`franvenlou`) — git name single token, no surname
- Taha MM (`tfrmma`) — no last name
- Idriss Afra, Pradnyesh Phadnis, dixia, exos777(handle) — `users.noreply` only
- Prasad Gajare, Lee Hall — already in DB (dup)

## Inserted (16)
Dennis Khan, Nathaniel Knapp, Xiaohua Hou, Deepak Garrepalli, Ludovico Luce,
Ali Muqeem, William O'Connell, Sylas Stacy, Ramzi Jebali, Ahmer Nadeem,
Hua-Shin Chang, Ahmad Reza Motezakker, Hector Xin, Vasisht Sudharsan,
Alexandros Sergiou, Alejandro Soto Franco.

## Next cycle recommendations
- Rotate retail angles: `covered call`, `wheel strategy`, `cash secured put`,
  `poor man's covered call`, `iron condor`, `theta gang`.
- Quant frontier p2+: `rough volatility` p2, `hull white` p3, `vasicek` p3,
  `local volatility` p2, `swaption` p2.
- Expect heavy dup — batch `email IN()` dedup is essential (this cycle had 0
  insert-time dups because pre-dedup caught ~25).
