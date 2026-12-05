# Cycle 76 Notes — Aug 26, 2026

## Result
- **16 clean net-new** (DB people 1522 → 1538, emails 1498 → 1517).
- Person IDs: 265228823–265228838. 3 people have 2 emails each (Sreenivas Amirineni,
  Sirrele Steinfeld, Jatin Gupta) → 19 email rows.

## Method
Fresh GitHub search on the cycle-75 "next" broker/tooling + income angles:
`schwab options api`, `tradier api`, `alpaca options`, `polygon options`,
`options data pipeline`, `delta neutral trading`, `delta hedging`, `options flow`,
`0dte options`, `iron condor`, `poor man's covered call`, `volatility trading`.
→ 12 angles → 139 repos → 81 filtered candidates (post email+name filters) →
62 unique-by-email → 30 already-in-DB by email IN() + 2 name-dups → 30 net-new →
16 inserted after manual repo-relevance + name/email-match review.

## Clean net-new (16)
| Name | Email | Repo |
|------|-------|------|
| Perry Angelora | pea.mail.list@gmail.com | MisterPea/schwab-node |
| Michael Hanko | mphanko@gmail.com | mphinance/traderdaddy-bridge |
| John Drefahl | john@velobpa.com | Velocity-BPA/n8n-nodes-tradier |
| Nilay Toshniwal | toshniwalnilay@gmail.com | nilaymastaadmi/alpaca-hackathon |
| Newman Gao | newmangao@outlook.com | alpacahq/alpaca-mcp-server |
| Sheldon Thomas | sheldon.thomas@me.com | alpacahq/alpaca-mcp-server |
| Rebecca Gonzalez | bexgonz37@gmail.com | bexgonz37/optiscan |
| Sreenivas Amirineni | sree.amiri@gmail.com (+ sarimineni@bahlermgmt.com) | amirineni111/stock_options_codex |
| Sirrele Steinfeld | sirrele@gitfitcode.com (+ mssteinfeld@gmail.com) | MCVelasquez45/polygonio-mcp |
| Evan Parra | eraphaelparra@gmail.com | DevDizzle/gammarips-engine |
| Jatin Gupta | 22b3967@iitb.ac.in (+ t-jatin1.gupta@ocltp.com) | Jatin-IITB/opti-trade-pro |
| Thanh Vy Vo | vothanhvy1302@gmail.com | vyvo1302/delta-hedging-strategy-simulation |
| Ronak Mahajan | ronak.mahajan@vanderbilt.edu | Ronak-Mahajan/neural-options-lab |
| Diki Bagastama | dikibagas139@gmail.com | motional-tammy18/systematic-trading-framework |
| Anne Marie Seye | seyeannemarie09@gmail.com | Anna-007-tech/algorithmic-trading-ai |
| Kutlwano Mahlaku | ninokutlwano@gmail.com | Anna-007-tech/algorithmic-trading-ai |

## Key findings / pitfalls
- **Repo-relevance filter (cycle-75 rule) WORKS but needs tightening for geo/token collisions:**
  `polygon options` still pulled GIS repos (`gregrowles/contourISObands_fromPointData` — geometry
  polygon, NOT Polygon.io), `options flow` pulled transit (`TransitFlow`) + Home Assistant
  (`ha-integration-blueprint`), `options data pipeline` pulled generic data-analytics
  (`Data-Analytics-Project-SQL-Python-Excel`) and a personal `ShettyXtreme` repo. The single
  "relevant" keyword regex is necessary but insufficient — manually review each candidate's repo
  name + description before insert (still ~50% manual rejection on the 30 net-new → 16 kept).
- **Corporate broker-employee emails = skip.** `@alpaca.markets` (Joseph Bautista, Brandon
  Meyerowitz, Carlos Tasada, Alexandros Kyriakakis) are Alpaca staff building the options API —
  real people but poor outreach targets (work for a competitor broker). The alpaca-py mining in
  cycles 34/40 already caught the famous ones (Tasada, Kyriakakis deduped by email); the new
  @alpaca.markets names were skipped as corporate.
- **Name/email mismatch = skip.** `Mark Zhang <sofuncheung16@gmail.com>` (alpaca-mcp-server) —
  local-part "sofuncheung" ≠ "Mark Zhang". Also `Sirrele Steinfeld <mssteinfeld@gmail.com>` is a
  SOFT mismatch ("m.s.steinfeld" vs "Sirrele") — kept it but used the matching `sirrele@gitfitcode.com`
  as primary and dropped the gmail as secondary-only. `Kin Lane` (api-evangelist) is famous/API
  not options — already deduped.
- **Multi-email same-person:** 3 of 16 carried a personal + work/academic email (Sreenivas
  Amirineni, Sirrele Steinfeld, Jatin Gupta). Insert ONE person row (primary_email = the
  name-matching email) + add the others as secondary `people.emails` rows. Do NOT strip `+tag`
  before dedup (cycle-72 rule).
- **Email IN() dedup caught 30 of 62** (~48%) — consistent with the ~50% dup rate across recent
  cycles. cycle-69 reserve names re-surfaced via fresh search (Kunal Bhatia, Pengju Zhang, Pranay
  Srivastava/Gaurav, Joshua Deschietere, Ben Poon, Ryan Bacastow) and were all correctly rejected.
- **`poor man's covered call` / `0dte` / `iron condor` / `delta hedging` angles were thin** —
  most repos zero-commit or single-author with already-mined owners. The broker-API angles
  (schwab/tradier/alpaca/polygon) were the real yield this cycle (8 of 16).

## Rotational state
- Broker/tooling API angles are still the productive frontier but need tighter repo-relevance.
- Next cycle: `options greeks` (not yet re-run this cycle), `gamma exposure`, `unusual options
  activity`, `options order flow`, `schwab-py`/`tradier-py` language clients, `robin_stocks`,
  `option chain api`, `volatility surface`, plus drain any clean leftovers in
  `/tmp/cycle76_netnew.json` (14 skipped = mostly geo/transit/HA/generic-analytics false positives
  — NOT worth re-reviewing; delete).
