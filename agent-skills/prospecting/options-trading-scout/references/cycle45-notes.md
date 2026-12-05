# Options Trading Scout — Cycle 45 (Aug 14, 2026)

## Result
**10 net-new prospects inserted** (DB: 825 → 835 options-scout people). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated. 0 failures. IDs 237127261–237127270.

## Strategy: Cycle 44's untried angles (0DTE + Rust/R quant + VIX + Matlab)

Ran 6 search angles (cycle 44's recommendation list). Core API was nearly exhausted (8 remaining) so used **git clone depth-50 only (zero API)** — no commits API calls. Search API (10/min) used for repo discovery.

| Angle | Yield note |
|-------|------------|
| `0dte options` (143 total) | **best fresh pool** — aicheung/0dte-trader (94★) → Eric Cheung; jefrnc/ibkr-odte-strategies → José Franco; marwinsteiner/ndx-0dte-gamma-imbalance → Marwin Steiner |
| `quantlib r` (47 total) | avhz/RustQuant (1793★) yielded 4 (Alex Lev, Mateo Argudo, Yasser Naji + already-in-DB) — Rust quant library, high-quality personal git configs |
| `vix trading strategy` (69) | aidinattar/Volatility-carry-trading-strategy → Aidin Attar |
| `options pricing matlab` (99) | mostly academic 0-9★ single-author; sabend/levy-option-pricing → Stephan Abend (only clean hit) |
| `quantlib r` page 2 (17) | all 0★ learning repos, no yield |
| `options pricing swift` (13) | **dead** — 90% non-finance garbage (boba apps, car pricing, parking) |
| `options trading julia` (1) | 1 repo, no yield |

## Prospects Added (10)
| Name | Email | Repo | ID |
|------|-------|------|-----|
| Alex Lev | levzx18@gmail.com | avhz/RustQuant | 237127261 |
| Mateo Argudo | mateoarg98@hotmail.com | avhz/RustQuant | 237127262 |
| Yasser Naji | yfnaji@gmail.com | avhz/RustQuant | 237127263 |
| Eric Cheung | nelsonct2222@gmail.com | aicheung/0dte-trader | 237127264 |
| Aidin Attar | attaraidin@gmail.com | aidinattar/Volatility-carry-trading-strategy | 237127265 |
| José Franco | jsfrnc@gmail.com | jefrnc/ibkr-odte-strategies | 237127266 |
| Ahmed Riza | dr.riza@gmail.com | ahmedriza/rust-quantlib | 237127267 |
| Marco Inacio | m@marcoinacio.com | randommm/quantlib-on-rust | 237127268 |
| Marwin Steiner | marwin.steiner@gmail.com | marwinsteiner/ndx-0dte-gamma-imbalance | 237127269 |
| Stephan Abend | st.abend@googlemail.com | sabend/levy-option-pricing | 237127270 |

**Strongest prospects:** Eric Cheung (94★ 0DTE IBKR bot author), José Franco (0DTE IBKR research), Marwin Steiner (NDX gamma arbitrage).

## Dupes caught (email dedup, 4)
- Jon Covington (jon.covington@gmail.com), Maximilian Muecke, Jeff Everett, Samuele Milanesi — all already in DB from earlier cycle (likely sibling scout overlap).

## Near-misses / skipped (handle-only or .local)
- `van-sprundel` (ramonvansprundel@gmail.com), `Олександра Главацька` (Cyrillic, firefoxconfetu@gmail.com), `dannyrussell53` (VRP), `linhnguyen215538` (Volatility-Study), `maxsiguenza2003-alt`, `naoki-takata` (naokibtc@gmail.com), `zach` (zach@tama.me, no last name), `paola` (paola.antonieta@gmail.com — name "Paola A Carvajal Almeida, CIPM" has comma; hold), Yilang Zhang (.local email).

## Recommended for Cycle 46
- **`0dte options` pages 2-4** — 143 repos, only page-1 (top 30) processed. Big fresh pool of 0DTE traders (the hottest retail options niche).
- **`vix trading strategy` pages 2+** — 69 repos, page-1 mostly processed.
- **`options pricing matlab` page 2** — 99 repos, page-1 scratched only.
- **`avhz/RustQuant` deeper depth (100-200)** — 1793★ Rust quant lib, page-1 depth-50 gave 4; deeper history likely more contributors.
- Re-try near-misses via GitHub profile API when core quota resets (handle-only authors with clean personal emails: ramonvansprundel, dannyrussell53, linhnguyen215538, naoki-takata).
- DO NOT re-run: `options pricing swift` (dead), `options trading julia` (1 repo), `quantlib r` page 2 (0★ junk), je-suis-tm/quant-trading (noreply), FlashAlpha-lab/* (Dobrowolski in DB), zrack/gex-terminal (Scott Zeitner in DB), YichengYang-Ethan/0dte-strategy (Yicheng Yang in DB).
