# Options Trading Scout — Cycle 40 (Aug 14, 2026)

## Result
20 net-new prospects inserted (DB: 788 → 808 options-scout people; emails +20). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated. IDs 237033184–237033203.

## Strategy: Cycle 39's "harvest reserves + deep-mine Java/C++/Matlab" recommendation

The 10 RESERVES listed in cycle39-notes were **already inserted by a prior cycle** (IDs 236909506–236909515, verified in DB). So this cycle pivoted straight to deep pagination of the big non-Python pools.

### Search angles (cycle 40) — paginated page 2-5 with per_page=20
| Angle | total | Pages | Yield |
|-------|-------|-------|-------|
| `options pricing cpp` | 159 | p1-5 | high (lookback, pricer, engine repos) |
| `options pricing java` | 124 | p1-5 | moderate (mostly student/false-match) |
| `options trading c++` | 72 | p1-4 | low-moderate |
| `options pricing matlab` | 99 | p1-5 | low (mostly noreply) |
| `black scholes java` | 31 | p1-3 | low |
| `options pricing groovy` | 0 | — | dead |
| `options pricing kotlin` | 5 | — | thin |

## Prospects Added (20)

| Name | Repo | Email | DB ID |
|------|------|-------|-------|
| Johanna Sitrac | JohannaRK/lookback-option-pricer-cpp | johanna.sitrac@gmail.com | 237033184 |
| Idriss Afra | Idriss-Afra/Black-Scholes-Pricer | idrissafra97@gmail.com | 237033185 |
| Wielly Halim | halim-quantlab/option-pricing-engine-cpp | wiellyhalim92@gmail.com | 237033186 |
| Cormac Cinnsealach | c0rmac/deep-quant-cpp | cormacpjk00@gmail.com | 237033187 |
| Maxime Beguin | Adam-zrg/Cpp-Pricing-Project | maxime.beguin24@gmail.com | 237033188 |
| Malo Bardin | Adam-zrg/Cpp-Pricing-Project | malo.bardin@gmail.com | 237033189 |
| Renaud Epine | ILIANGD/cpp_pricer_project | rdelepine8@gmail.com | 237033190 |
| Yi Zhang | yizhangele/OptionPricingModels | yzhang120@e.ntu.edu.sg | 237033191 |
| Devraj Katkoria | DevrajK721/OptionsPricingCPP | dk721@ic.ac.uk | 237033192 |
| Adarsh Agarwala | agarwaladarshcoding-maker/Monte-Carlo-Project-Simulator | agarwaladarsh.coding@gmail.com | 237033193 |
| Pranav Kalaiselvan | pranavkalai/monte-carlo | pranavkalai04@gmail.com | 237033194 |
| Arnaud Krolvelfarmas | isabellafonsecan/pricer-cpp | arnaud.krolvelfarmas@ensae.fr | 237033195 |
| Tymoteusz Mierzanowski | TMierzanowski/Option-Pricing-Cpp | tymekm03@gmail.com | 237033196 |
| Dario Arena | Petersoj/alpaca-java | dario.arena87@gmail.com | 237033197 |
| Balaji Kandavel | Petersoj/alpaca-java | balajikandavel@gmail.com | 237033198 |
| Daniel Mejer | Petersoj/alpaca-java | dmejer@wp.pl | 237033199 |
| Doug Graham | Petersoj/alpaca-java | dsgraham@gmail.com | 237033200 |
| Szigeti Rebeka | NexTrade-Broker-Platform/order-service | szigeti_rebeka@yahoo.com | 237033201 |
| Gal Zoltan | zalgoli/cpp_options_pricer | galzoltan.jr@gmail.com | 237033202 |
| Benjamin Marguin | Marceeell1/CPP_options_pricing | marguinbenjamin@gmail.com | 237033203 |

## Dedup / noise handling

- **Email dedup (all sources) caught:** Sidiki Keita, Olivier Chorchos, Emanuele Saccoliti, Plamen Stilyianov, Inder Chandel, Srimat Srivats, Marcus Hightower, Fahad Sarwar, Daniel Tordai, Darius Pop, Macra Alexandru, Jeya Kumar, Kabinan Balakrishnan, Alec Reynen.
- **Name-variant dedup (scoped to options-scout) caught:** "Jeya Kumar" vs existing "Jeya Krishna Kumar" (same email), "Inder Chandel" vs "Inder Singh Chandel", "Plamen Stilyianov" (yahoo alt email).
- **Filtered as noise/false-match (loose GitHub keyword matching):** coffee-shop billing, hotel, travel-cost-optimizer, bike-rentals, price-tracker, sky-hunt, noon-bot, MariaAlpha repos. Add repo-name/description regex filter.
- **Filtered by quality:** Apple private-relay (`privaterelay.appleid.com`), non-ASCII git names (`Dragos ドラゴス`), corporate domain (`@amazon.com`), ambiguous/mismatched names (Ley Now=adrian.collignon, Zer Val, Adam zrg, Nicnic).

## Operational Notes

- **`options pricing cpp` (159 repos) is the deepest remaining pool** — pagination p2-5 with per_page=20 surfaced ~12 new leads. Page 1 only gets you the top ~12; MUST paginate to reach fresh repos.
- **`Petersoj/alpaca-java` yielded 4 clean prospects** (Dario Arena, Balaji Kandavel, Daniel Mejer, Doug Graham) — a multi-contributor Java Alpaca-trading repo never mined before. Java broker-API repos are a fresh sub-niche.
- **GitHub search returns ~30% false matches** on "options pricing X" (student CRUD apps, unrelated projects with a stray "option" word). Filter on repo description + name.
- **Full-table `people.people` name scan TIMES OUT** (205M rows, >60s). Do NOT `SELECT ... FROM people.people` without a `WHERE source=` filter. Rely on: (1) email IN() dedup across all sources, (2) name dedup scoped to `source='options-scout'`.
- **`options pricing matlab` paginated past peak** — mostly noreply/.local now. Deprioritize.

## Recommended for Cycle 41
- `options pricing cpp` (page 6+, and re-mine p1-3 with fresh eye — the 159-repo pool is still ~60% unscratched).
- `options trading c++` (page 5+, 72 repos).
- New: `alpaca java` / `ibkr java` / `robinhood java` (Java broker-API ecosystem — Petersoj/alpaca-java proved productive).
- New: `options pricing csharp` / `options trading dotnet` (re-check — .NET was productive cycle 25).
- Avoid: groovy (0), kotlin (thin), matlab (past peak), python (saturated), awesome-lists (saturated), fresh-created sweeps (stale).
