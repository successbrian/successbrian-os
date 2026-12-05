# Cycle 74 Notes — Aug 24, 2026

## Result
- **18 net-new** (DB people 1486 → 1504, emails 1462 → 1480)
- Person IDs: 263535400–263535408 (reserves) + 263535431–263535439 (fresh)

## Method
1. **Drained `/tmp/opt73_reserves.json` (9 reserves) — all clean, zero dup.** Anand Bitra,
   Jean Fiani, Kasi Raman, Pavan Kumar, Subham Khinchi, Nihal Gowda, Samrendra Singh,
   Manjunath Nadkalpur, Arun Castro.
2. **Fresh GitHub search — 6 quant/vol angles** (the cycle-73 "next" recommendation):
   `local volatility model`, `heston model calibration`, `sabr model`, `rough volatility`,
   `variance swap pricing`, `short rate model`.
   → 60 repos → ~55 cloned (`--depth 60`) → 66 unique author-emails → ~22 clean candidates
   (post-filter) → **12 already-in-DB by email (~55% dup)** + 1 name-dup → **9 net-new inserted**.

## Fresh inserted (9)
| Name | Email | Repo/angle |
|------|-------|-----------|
| Sergej Schweizer | sergej.schweizer@gmail.com | stochastic-modeling (email-recovered from "SSC") |
| Raghav Gupta | raghavgupta82006@gmail.com | Heston deep-learning |
| James Ezeilo | jamesezeilo@live.com | vol-surface calibration |
| Egor Galkin | lifeofwhitedesiigner@gmail.com | hyperbolic-vol-geometry |
| Paul-Antoine Gaide | paul-antoine.gaide@ensta-paris.fr | Variance-Swap (ENSTA Paris) |
| Mathieu Jacquet | jacquet.mathieu.01@gmail.com | eurostoxx-iv-rv-backtest |
| Jean Terry | jean.terry51515@gmail.com | variance-swap-vol-trading |
| Paolo Onardi | paolonardi2003@gmail.com | volatility-swaps-theory |
| Lorenzo Visona Dalla Pozza | lorividipi@gmail.com | Heston calib/pricing/hedging |

## Key findings / pitfalls
- **Quant/vol angles now ~55% dup-by-email** — just like retail. The recommended cycle-73
  pivot (`local vol`/`heston`/`sabr`/`rough vol`/`variance swap`/`short rate`) is heavily mined.
- **Name-dup with a DIFFERENT email caught by source-scoped name dedup** — Marcin Tabisz
  (mtabisz241@gmail.com) was already in DB under marcin.tabisz@dida.do. Email `IN()` said
  net-new; the name backstop caught it. Confirms cycle-72 rule: ALWAYS run name dedup.
- **Already-mined re-observed:** Manav Sannappanavar (ManavSann11), Alejandro Soto Franco,
  Vignesh Kumar, Simone Busoli (IBKR risk MCP), Arnav Sharma, Vatsal Maniar, Ilian Khiter
  (student-cs.fr), Felix Michielsens, Brecht Kerckhove, Yuqing Yan, Michael Lumor, Billie Yu,
  Alvaro Sanchez de Carlos — all dup-by-email.
- **New garbage confirmations:** machine-hostname emails still leaking through git log
  (`@kushagras-macbook-pro.local`, `@macbook-air-de-venlou.local`, `@helions-air.home`,
  `@laptop-vmbbujoh.fritz.box`), `QuantCodeAutomata` = automated bot org (skip),
  `dependabot[bot]`, `student@example.com`.

## Rotational state
- Both retail AND quant/vol academic angles are now ~50-55% dup-by-email.
- Next cycle: pivot to **broker/tooling + income-strategy angles** that are less mined:
  `options market making`, `gamma exposure`, `option screener`, `options income`,
  `buy write`, `covered call screener`, `options wheel bot`, `tastytrade api`,
  `robinhood options api`, `ibkr options api`, `thinkorswim api`.
