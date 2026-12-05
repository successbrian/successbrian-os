# Options Trading Scout — Cycle 46 (Aug 17, 2026)

## Result
**38 net-new prospects inserted** (DB: 835 → 873 options-scout people). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated. 0 failures. IDs 237529923–237529925 (wave 1) and 237534614–237534650 (wave 2).

## Strategy: 2 waves, 32 search angles, ~200 repos cloned (depth-50)
No core API (unauthenticated, ~10/min search limit respected with 6.5s throttle). Search API for discovery, `git clone --depth 50` + `git log` for author extraction.

### Wave 1 — broker/Indian angles (SATURATED, only 3 net-new)
`options trading fyers/angelone/dhan python` (0-3 repos each), `nifty/banknifty options trading python`, `options trading nse india python`, `zerodha`, `alpaca`, `robinhood`, `tradier`, `polygon.io`, `futures options`, telegram/discord bot, wheel/covered-call ETF.

**Finding:** Every high-value author in this pool was already in DB (Mahesh Deshwal, Parth Joshi, Ankit Singh, Subash Krishnan, Nikhil Shinde, Mark Velasquez, etc.). Wave 1 net-new: Kevin Lago, Hongru Chen, Subal Manchanda.

### Wave 2 — non-Python academic/compiled-language frontier (RICH, 35 net-new)
| Angle | Yield note |
|-------|-----------|
| `options pricing cpp` (20) | **rich** — eliasroub (Roubache), sfeirc (Clovis Sfeir), GasparCoquet, VictorAugustoCorrea, DThomas-Statistics (Dafydd Thomas), Dan-Searles |
| `black scholes cpp` (20) | Henry Nwagwu, Vatsal Maniar, Pratyush Gupta, Ayush Kumar Singh |
| `options pricing matlab` (20) | **academic** — Federico Agostinelli (polimi.it), Mohammed Moniruzzaman Khan (uu.se), Francesca Mammarella, Marco Gretter, Giovanni Pascucci, Thomas Kirk, Anton Waldron, Stefano De Amici |
| `quantlib options pricing` (20) | Jyotiraditya Rathore, Justin Lin, Raja Chaiban, Christian Lucas, Keming Zhang, Tianyang Gao |
| `options chain analysis python` (20, deeper) | Kevin Gao (sputnik792), Ansh Dani (asu.edu), Alejandro Tirado, Ioannis Psychogyios, Ajay Singh, Deepak Kumar, Arnav Pande, Isha Verma, Kaustubh Patil |
| `ibkr options python` (20, deeper) | Lu Yang, Zenith Lee, Yuvraj Khanna, Mathias Stadler, Nishith Mareddy, Jules Verdez |
| `options greeks rust` (20) | Gleb Dianov (protonmail), Mayank Lavania, Przemyslaw Olszewski |
| `options pricing haskell` / `scala` / `fsharp` | small but clean — Paul Lopez, Cale Sennett, Anthony Mulcahy, Ashwin Siripurapu (stanford.edu), Gerard Basler (leonteq.com), Marcin Kostrzewa |

### Dead / do NOT re-run
- `options pricing swift` — still garbage (boba/car/parking apps), confirmed dead.
- `options trading elixir` — 0 repos.
- Indian broker angles (fyers/angelone/dhan) — 0-3 repos, already mined.

## Prospects Added (38) — key ones
Kevin Lago (kevinthelago@gmail.com), Hongru Chen (hongru.chen@foxmail.com), Subal Manchanda (subal.manchanda@gmail.com), Clovis Sfeir, Henry Nwagwu, Vatsal Maniar, Dan Searles, Dafydd Thomas, Gaspar Coquet, Victor Correa, Daniel Jackson, Pratyush Gupta, Ayush Singh, Francesca Mammarella, Gleb Dianov, Phil Beadling, Ashwin Siripurapu, Marcin Kostrzewa, Jules Verdez, Lu Yang, Zenith Lee, Yuvraj Khanna, Morwane Mavro, Mathias Stadler, Nishith Mareddy, Ansh Dani, Alejandro Tirado, Ioannis Psychogyios, Ajay Singh, Deepak Kumar, Arnav Pande, Isha Verma, Kaustubh Patil, Keming Zhang, Christian Lucas, Jyotiraditya Rathore, Justin Lin, Raja Chaiban.

**Strongest prospects:** Ashwin Siripurapu (Stanford), Gerard Basler (Leonteq), Federico Agostinelli (Politecnico di Milano), Mike Kipnis (QuantLib ql_rest author — skipped, already in DB).

## Recommended for Cycle 47
- **`options pricing matlab` page 2+** — 99-repo pool, only page-1 (20) processed. Rich academic authors with university emails.
- **`options pricing cpp` page 2+** (159 repos) — page-1 processed.
- **`black scholes cpp` / `options greeks rust` page 2+** — deeper pagination.
- **`quantlib options pricing` page 2+** — fresh.
- Handle-only near-misses worth GitHub-profile recovery when core quota resets: harryho71 (harryho71@yahoo.com.hk — already in DB), canciosamuel4 (canciosamuel4@gmail.com), taff1887 (danieljackson1887@gmail.com — inserted as Daniel Jackson), rinopatrick (patrickrogz13@gmail.com).
- DO NOT re-run: `options pricing swift`, `options trading elixir`, Indian broker angles (fyers/angelone/dhan), all wave-1 broker/Indian angles (saturated).
