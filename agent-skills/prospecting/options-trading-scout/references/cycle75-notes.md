# Cycle 75 Notes — Aug 24, 2026

## Result
- **13 clean net-new** (DB 1504 → 1522 raw; 13 valid + 5 post-review invalidated).
- Person IDs: 263535821–263535846 (18 inserted raw, 5 neutralized, 13 clean).
- Emails 1480 → 1498 (+18 raw).

## Method
Fresh GitHub search on the cycle-74 "next" broker/tooling + income-strategy angles:
`options market making`, `gamma exposure`, `option screener`, `options income`,
`buy write options`, `covered call screener`, `options wheel bot`, `tastytrade api`,
`robinhood options api`, `ibkr options api`, `thinkorswim api`, `cash secured put`.
→ 12 angles × 10 repos → 55 clean candidates → 24 net-new → 10 auto-inserted + 14 reserves.
Post-review: 5 of the 10 auto-inserts were garbage → invalidated; 8 of 14 reserves clean → inserted.

## Clean net-new (13)
| Name | Email | Repo/angle |
|------|-------|-----------|
| Satvik Mittal | satvikmittal638@gmail.com | QuantStorm-2026 |
| Axel Jarry | axel.jarry@gmail.com | terminal-front-office |
| Anant Srivastava | anantsrivastava30@gmail.com | GEX (gamma exposure) |
| Ethan Liu | eveflyhigh12345@gmail.com | options_screener |
| Abhishek Sarkar | abhisrkr007@gmail.com | manage-your-money |
| Peter Karaverdian | petedian@gmail.com | gexdashboard |
| Juan Camilo Quintana | juancamiloquintana@gmail.com | API_TastyTrade |
| Eustace Goh | evangohsg@gmail.com | IBKR_workbench |
| Kabir Sewrathan | kabirsewrathan8@gmail.com | LLM-algo-trader |
| Felipe Lima | felipe.lima@gmail.com | tos-wsjson-client |
| Brandon Ros | brandonros1@gmail.com | thinkorswim-api |
| Trey Thomas | treythomas93@gmail.com | python-trading-bot-with-thinkorswim |
| Nathanael Aninweze | nathanael.aninweze@outlook.com | robinstock-go |

## Key findings / pitfalls (NEW)
- **Repo-relevance post-review is now MANDATORY.** The broker/tooling search tokens collide
  HARD with unrelated repos — this cycle `ibkr options api`/`option screener`/`cash secured put`/
  `thinkorswim api` pulled in `WALLET-CORPORATE-SHIPPING...`, `Java-assignments`,
  `CoffeeMachine-`, `NextDayMoodPrediction_DataMiningTechniques_A1`, `meow-meow-hood`.
  5/10 auto-inserts were this collision garbage. Filter candidates by repo-name relevance
  (must contain an options/trading keyword: option, wheel, theta, gex, gamma, covered, put,
  call, ibkr, tastytrade, thinkorswim, tos, robinhood, vol, hedge, spread, screener, front-office,
  algo-trad, quant, strategy, trade) BEFORE insert — not just email/name.
- **`bot@` bare local-part slipped through.** "Ai Board Orchestrator <bot@profdrtan.com>" — the
  git name "Ai Board Orchestrator" didn't match BOT_NAME_RE (no "bot" token) and email local
  "bot" didn't match the `bot@` pattern (which needs `bot@` literal). Add bare `^bot$` local-part
  + name tokens `orchestrator`/`board`/`codex`.
- **Generic contact emails = skip.** `contact@aikungfu.dev` (quantum-maestro) is a site contact,
  not a personal email. Add `^contact@`/`^info@`/`^hello@`/`^team@` to skip list.
- **Pseudonym surnames:** `Verita Codex` (surname "Codex"), `Abuesser Me` (surname "Me"),
  `Mr Kierancarroll` ("Mr" prefix) — skip.
- **Productive fresh frontier confirmed:** TastyTrade API, ThinkOrSwim API (tos-wsjson-client,
  thinkorswim-api, python-trading-bot-with-thinkorswim), IBKR workbench, GEX dashboards,
  robinstock-go (Robinhood Go client). Broker/tooling repos have real developer emails.

## Rotational state
- Broker/tooling angles are productive BUT need repo-relevance post-review to cut collision garbage.
- Next cycle: continue broker/tooling + add `options greeks`, `delta neutral`, `volatility trading`,
  `options data pipeline`, `schwab options api`, `tradier api`, `alpaca options`, `polygon options`.
  Drain `/tmp/opt75_reserves.json` leftovers only after repo-relevance filtering (6 leftover entries
  are mood-prediction/meow/super-arrow garbage — most NOT relevant).
