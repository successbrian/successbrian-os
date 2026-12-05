# Options Trading Scout — Cycle 43 (Aug 14, 2026)

## Result
**9 net-new prospects inserted** (DB: 808 → 817 options-scout people). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated. 0 failures. IDs 237062148–237062156.

## Strategy: QuantLib Python pool page 2-3 (cycle 42's primary rec)

`quantlib python` (122 total repos) pages 2+3 = ~58 repos, cloned 30, yielded 11 clean emails → 9 net-new after email dedup. This was the last big QuantLib-Python yield; the pool is now ~75% mined.

## Prospects Added (9)
| Name | Email | Repo | ID |
|------|-------|------|-----|
| Yassine Idyiahia | yassine.id@gmail.com | quantales/pyquantlib | 237062148 |
| Anthony Si | anthony.si@monetatech.com | xyicheng/quantlib-server | 237062149 |
| Andrew Yang | evil_eve_live@outlook.com | younthu/QuantLibPythonExamples | 237062150 |
| Lakhwinder Singh | lakhwindersingh@yahoo.com | lakhwindersingh/nb_quantlib | 237062151 |
| Maximilian Nitsch | maximilian.nitsch@gmx.de | NitschMax/quantlib_lite | 237062152 |
| Jordan Mitchel | jmitchel24@gmail.com | JordanMitchel/Risk-Analytics-Suite | 237062153 |
| Jose Alcala-Burgos | vidal.alcala@gmail.com | vidalalcala/option-hedging | 237062154 |
| Goutham Balaraman | gouthambs@gmail.com | gouthambs/docker-quantlib-python | 237062155 |
| Kelly Mao | kellymaokk93@gmail.com | Makkkelyie/yield-curve-analysis | 237062156 |

**Goutham Balaraman = author of the QuantLib Python Cookbook** — strongest prospect this cycle (known quant practitioner).

## Dupes caught (email dedup)
- Tianyang Gao (tianyang.gao@ucdenver.edu) — already in DB
- Tim Turin (timturin@gmail.com) — already in DB

## Near-misses / skipped (handle-only, null profile name)
`michn` (mnematnejad@gmail.com), `ajsinha` (ajsinha@gmail.com), `bill18` (fin.hcny@gmail.com), `StormyZizou` (Bharat.s007@gmail.com), `WilliamAlexJ` (William-j2002@outlook.com) — all 5 GitHub profiles returned `name: null`, no bio email. Could not recover last names → skipped. `Prateek2690` has a typo email (`bhatnagar.prateek90@gmail.comm` — double 'm'), skipped.

## Recommended for Cycle 44
- **QuantLib Python pool is now ~75% mined.** `quantlib python` pages 4-5 (last ~28 repos) remain but are mostly cross-referenced forks already seen. Low priority.
- **UNTRIED angles still open (highest priority):** `black scholes c++`, `option pricing go`, `options trading go`, `monte carlo options c++`, `quantlib r`, `options greeks c++`, `iron condor python`, `0dte options`, `vix options python`, `volatility surface c++`.
- `quantlib cpp` page 2 + `quantlib swig` / `qlpython` wrappers.
- Re-try `quantlib java` (8 repos) with 6.5s throttle — hit rate limit cycle 42.
- DO NOT re-run: quantlib python p1-3, options pricing java p1-3, awesome-quant, alpaca-py, Indian brokers, streamlit/greeks Python, QuantConnect/Lean, Julia, NexTrade-Broker-Platform/*, CIInc/*.
