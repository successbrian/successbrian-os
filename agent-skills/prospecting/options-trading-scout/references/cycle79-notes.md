# Cycle 79 Notes — Aug 26, 2026

## Result
- **7 clean net-new** (DB people 1621 → 1628, emails 1601 → 1608). IDs 267301904–267301910.
- Every person has primary_email + emails row (verified via JOIN).

## Method
9 retail angles (`covered call options`, `wheel strategy options`, `theta gang`,
`option greeks dashboard`, `gamma exposure options`, `unusual options activity`,
`option order flow`, `iron condor`, `cash secured put`) → 156 repos cloned
(`--filter=blob:none --no-checkout`) → 193 raw authors after bot filters →
69 curated → 24 net-new after email/name dedup → **7 clean after post-review**
(17 rejected).

## Clean net-new (7)
- Jason Lu — gamma-exposure-pacific (GEX dashboard)
- Sean Varikat — options-pricer
- Andrey Bliznyuk — trade-option-flow (email `bliznyuk.andrey` = last.first → swap)
- Adithya Sharma — options-pricing-dashboard
- Josh Panebianco — gex-options-flow
- Soham Sharma — Black-Scholes-Greek-Risk-Dashboard
- Esther Garcia — Quant-Option-Pricing-Engine (email `esthergarcrod` → Esther García)

## Key findings / pitfalls
- **Retail angles are now ~exhausted.** Nearly every real options repo author
  already in DB: Sascha Kolski, Dennis Khan, Nathaniel Knapp, Henry Zhang,
  Craig Elliott, Dave Nye, Laurence Jin, Pushkar Jain, Knox Matthews,
  Kenny Kriberney, Daksh Rai, Mark Quinn, Saurav Kumar, Soyeb Hoque — all
  email+name dedup caught (prior cycles). 7 net-new is the real ceiling for
  retail this late in mining.
- **~70% post-review rejection on retail** (24 net-new → 7 clean). Token-collision
  false positives: `Techno-Cart` (e-comm), `Flower-Bouquet-shop`, `Payment-gateway-UI`,
  `PayPilot`, `Cupcake_app`, `PeakLedger`, `TileFlowAI` — "call"/"put"/"flow"/"wheel"
  collide with non-options repos. Always post-review repo NAME + desc before insert.
- **Org/brand git names ≠ people:** `Kripta Studios` (Gex-Dashboard-Live),
  `Labinator Services` (awesome-institutional-trading), `Prompt Force Prime`
  (voldash) — skip.
- **Corp emails to add to skip list:** `@orsted.com`, `@gbritsolutions.com`,
  `@bumblebeecreatives.com` (Indian dev shops on theta-gang repos), `@google.com`.
- **Name reversal:** email local-part `last.first` (bliznyuk.andrey, hoquesoyeb)
  → the git name is the person but must swap to `first last`.

## Next cycle
Retail saturated. Pivot to spread-strategy / higher-order-greek angles not yet
mined: `poor man's covered call`/`pmcc`, `0dte`, `vanna charm`, `skew`,
`vol smile`, `term structure`, `vix options`, `spx 0dte`, `long straddle`/
`strangle`/`butterfly`/`ratio`/`calendar`/`diagonal spread`, `option screener`,
ticker-specific (`spy options`, `nvda options`, `qqq options`).
