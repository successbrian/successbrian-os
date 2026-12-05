# Cycle 64 (Aug 21, 2026) — Drain cycle-63 reserves + fresh search

**Result: 60 net-new** (DB 1193 → 1253, emails 1169 → 1229).
- **45** drained from `/tmp/cycle63_netnew_reserves.json` (all clean, 0 dup, 0 skip).
- **15** inserted from a fresh search on cycle-63 recommended angles.
- **81 clean reserves** saved to `/tmp/cycle64_netnew_reserves.json` for cycle 65.

## What ran (fresh search — 11 angles)
`exotic option pricing` (p1-2), `local volatility dupire`, `local volatility model`,
`swaption pricing` (non-cpp), `hull white model` p2, `vasicek model` p2, `short rate model` p2,
`rough volatility`, `variance swap pricing` p2, `sabr model` p2.

279 unique repos → 151 curated candidates → 15 inserted + 81 reserves.

## Yield notes
- **`exotic option pricing`**, **`local volatility dupire`**, **`swaption pricing`**, **`rough volatility`**
  all productive — academic thesis/student pools (Polimi, ENIT Tunisia, ESILV student-cs.fr, UTM.tn).
- **`variance swap pricing` p2 = EMPTY (0 repos)** — page 2 exhausted, dead angle.
- **`hull white model` p2 / `vasicek model` p2 / `short rate model` p2 / `sabr model` p2** — still yielding.

## Fresh-inserted (15)
Giulia Lionetti, Gustavo Jorge, Enrique Zafra, Amitabh Gogoi, Mohamedamine Saidane,
Shaik.Abdul Sammed, Vadim Leshkov, Ilian Khiter, Mayuri Kawale, Matteo Lagona,
Ricky Baudone, Duan York, Krzysztof Roman, Felix Guex, Luca Silva.

## Recommended for Cycle 65
- **Drain `/tmp/cycle64_netnew_reserves.json` first** (81 clean, zero clone cost).
- New angles: `exotic option pricing` p3+, `local volatility` deeper, `swaption` p2+,
  `rough volatility` p2, `hull white` p3, `vasicek` p3, `short rate model` p3.
- Dead: `variance swap pricing` (p2 empty).
