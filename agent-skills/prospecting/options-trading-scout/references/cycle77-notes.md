# Cycle 77 Notes — Aug 25, 2026

## Result
- **46 clean net-new** (DB people 1538 → 1584, emails 1517 → 1563).
- Person IDs contiguous (last 46 in options-scout). Every person has primary_email + matching
  emails row — no silent drops (DO-block RETURNING id INTO pid pattern used).

## Method
Fresh GitHub search on the cycle-76 "next" angles: `options greeks`, `gamma exposure`,
`unusual options activity`, `options order flow`, `schwab-py`, `tradier-py`, `robin_stocks`
(7 of 9 angles fired before search quota). 127 relevant repos → cloned 107 with
`--filter=blob:none --no-checkout` → 538 raw author-lines → 92 after filters → 55 curated
(personal-email only) → 9 email-dup + 0 name-dup → **46 net-new**.

## Clean net-new (46) — grouped by repo family
**Options-specific (highest relevance):**
| Name | Email | Repo |
|------|-------|------|
| Harsh Kantariya | harshkantariya.work@gmail.com | IggyIkenna/greeks-service |
| Stefan Stanescu | s.stanescu@outlook.com | MajorScruffy/OptionLab |
| Brendan Han | brendanwbhan@gmail.com | brendanhan000/gamma_exposure |
| Daniel Oliveira | danieloliveira3303@gmail.com | daniel3303/Equibles |
| Daksh Rai | dakshrai0206@gmail.com | dxkshrxi/options-market-making-simulator |
| Rajat Kumar | kumarrajat10101@gmail.com | rkxdop69/cuda-option-pricer |
| Timothy Habashy | thabashy@mit.edu | timothyhabashy/Monte-Carlo-Option-Pricing-Engine |
| Wajedul Haque | wajedulhaque2@gmail.com | wajedulhaque2/Options-Pricing-Project |
| Arnav Joshi | arnavj1@umbc.edu | sridhu1988/options-tracker |
| Saurav Kumar | arthur14202000@gmail.com (dup — already in DB) | Arthur-101/Option-Flow-Analyzer |
| Florian Kovacevic | florian.kovacevic00@gmail.com (dup) | Florian-KOVACEVIC/Options-Lab |
| Gaspar Coquet | gasparcoquet@hotmail.fr (dup) | GasparCoquet/Cpp-Black-Scholes-Pricer |
| Anant Srivastava | anantsrivastava30@gmail.com (dup) | anantsrivastava30/GEX |

**Broker-API (Schwab/Tradier/Robinhood):** Joseph Tricarico (joetric/python-schwab),
Alex Reed + Manuel Rueda + Dhonn Lushine (manrueda/schwab-python-api-hardened),
Matt Garabedian (mattg87/schwab-api), Michael Erps (merplerps/schwab-streaming-client),
Peter Stinner + Philip Eaton + Simon Que (phileaton/tradier-python),
Joshua Webb (jcurtiswebb/tradier-pyclient), Jafer Haider + Robert Leonard + William Miller
(rleonard21/PyTradier), Tyler Bowers + Varun Jayathirtha (varunjm/Schwab-API-Python),
Bryant Clark (bryantclark/SchwabGym), Daniel Hanson (danhanson/python-tradier),
Andy Gayton (cablehead/python-tradier), Mateo Segura (robinhood-sdk), John Rivera (Equibles).

**Robinhood library contributors (generic retail, lower priority but valid):** Ahmet Bakan,
Alex Saveau, Bryan Lozano, Daniel Kozhemyako, Joshua Fernandes, Matthew Finlayson, Noah Fields,
Omotunwase Olubayo, Ravi Bharadwaj, Sachin Paryani, Sanath Nair, Sean Hwang, Vivek Sah,
Henry Zhang, Jordan Raisher (all DhruvaBansal00/robin_stocks_v2); Mark Quinn (finsite),
Kevin Anderson (kamaun/stock_trader).

## Key findings / pitfalls
- **Search rate limit hits HARD at ~7 requests.** Started at `search: 10/10`, but `option chain
  api` and `volatility surface` (requests 8 & 9) both returned `API rate limit exceeded`. The
  unauthenticated search quota is effectively **~7 requests/min**, not 10. Keep angles to ≤7 per
  cycle OR add ~8s sleep between search calls.
- **Broker-API + greeks + gamma-exposure angles = fresh frontier.** Only 16% dup (9/55), vs the
  usual ~50%. These angles had never been systematically mined as a group. Re-mine `schwab`/`tradier`/
  `robin_stocks` language clients and `greeks`/`gamma exposure` variants next cycles.
- **NEW email filter: `@126.com`** (NetEase Chinese provider, same family as `@163.com`).
  `skw_kevin@126.com` + `tony3641@126.com` appeared — skip. Add to provider blocklist.
- **NEW garbage-name artifacts:** git names with hostname suffixes `[mainlaptop]`, `[rootlaptop]`,
  `(orphan-wip)` and `agent-orchestrator <orchestrator@...>` slipped past the simple BOT_NAMES
  regex. Add `[`/`]`/`(`/`)` bracket suffixes + `orchestrator` local-part to filters.
- **NEW corporate domains to skip:** `@petco.com` (Alex Reed — employee-ID local-part `305197@`),
  `@disney.com`, `@nexhealth.com`, `@cognite.com`, `@planisware.com`, `@opttek.com`, `@tecware.com`,
  `@echo.com`, `@getcovey.com`, `@kinetixsolutions.com`, `@zero.networks`. Prefer the person's
  personal email when both present (e.g. Alex Reed → alexreed1192@gmail.com, not 305197@petco.com).
- **Initial-only first names still appear:** `W. Morris <waaronmorris@gmail.com>` — skip (1-char
  first name), don't guess the expansion.
- **`joetric` = Joe AND Joseph Tricarico** (same email `jtricarico@gmail.com`, two git names) —
  consolidated to one row.

## Rotational state
- Broker/tooling + greeks/gamma-exposure is the productive frontier (46 net-new, low dup).
- Next cycle: `volatility surface` + `option chain api` (rate-limited this cycle — retry),
  `schwab-py`/`tradier-py` p2+ pagination, `tastytrade api`, `thinkorswim api`, `ibkr options`,
  `greeks dashboard`, `delta neutral`, `gamma flip`, `max pain`, `unusual options activity` p2.
