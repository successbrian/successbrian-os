# Cycle 78 Notes — Aug 25, 2026

## Result
- **37 clean net-new** (DB people 1584 → 1621, emails 1563 → 1601).
- IDs contiguous 266799824–266799860. Every person has primary_email + emails row (38 email
  rows = 37 primary + 1 secondary for Steve Janke: swj@pobox.com + steveja007@gmail.com).

## Method
Fresh GitHub search on the cycle-77 "next" angles: `volatility surface`, `option chain api`,
`tastytrade api`, `thinkorswim api`, `ibkr options`, `max pain`, `delta neutral` (7 angles,
8s sleep between searches — no rate-limit hit). 161 unique repos → cloned ~130 with
`--filter=blob:none --no-checkout` → 132 raw author-lines after filters → 63 curated (name+email
recovery) → 26 email-dup + 21 name-dup → **37 net-new**.

## Clean net-new (37) — grouped by angle
**Volatility surface:** Krish Yadav, Lorenzo Scimia, Hemang Varshney, Alec Teff, Aabhas Parande,
Richard Amaya (volsurf-rs), Pramod Jadhav, Deepak Garrepalli (DUP).
**Option chain:** Nick Ashouri, Ayush Nafdey, Simon Chiabo, Chencheng Zhang, Vishal Shukla,
Spandan Chakraborty, Michalis Kargakis (eurex-refdata-mcp), Akash Kumar.
**Tastytrade:** Xavier Mandeng, Olivier Louvignes (mgcrea), Vladimir Franca de Sousa,
Benjamin Vogel, Winston Kotzan.
**ThinkOrSwim:** Jason Tange, Jonathon Ogden (TOSDataBridge), Steve Janke.
**IBKR options:** Rajashekhar Ramineni, Rafael Aragon, Brandon Lim, Malek Jary, Samir
Sheldenkar, Dmytro Vietrov.
**Max pain:** Mehmet Burhan, Bhargav Vasireddy, Celine Yu, Ethan Kan.
**Delta neutral (options-only):** Fauzaan Shareef, Alex Hamilton, Rahul Yadav, Benjamin Khandpur.

## Key findings / pitfalls
- **`max pain` angle pulls heavy non-options false positives** — gaming scripts (BloxFruit),
  medical pain repos. `delta neutral` pulls crypto funding-rate-arbitrage (Hyperliquid/GRVT/
  Ethena/Kerne/UXD) that is NOT options — filter to options-adjacent repos only. `ibkr options`
  pulled a Kubernetes TUI (`k4s`) via token collision.
- **`api-evangelist/*` repos are all Kin Lane's API-doc repos** (tastytrade, etrade, IBKR,
  marketdata, uxd, ethena) — corporate/API-evangelist, skip (already deduped cycles ago).
- **Broker/tooling angles are now ~50% mined** — 26 of 63 curated were email-dup (abhinav.kurra,
  alexander.cartwright, brandonros, cameronscarp, crollila, felipe.lima, francisco@quanttrading,
  kevinyuangao, nadiralikhanofficial, oskie0316, petedian, psyb0t, simone.busoli, siongsheng,
  treythomas, tyjodu, yy85@illinois, jsfrnc, xanderrobbins, deepakgarrepalli, msannappanavar,
  gborrol585, e-pguerreiro, juancamiloquintana, alexandru.georgescw, alexander.cartwright21).
  Name-dup backstop caught 21 more (some overlapping). Fresh frontier is shifting toward
  greeks/gamma/max-pain/vol-surface dashboards.
- **Placeholder/ambiguous skip confirmed:** `your-real-github-email@something.com` (Congyi),
  `test@test.com` (Test User), `root@srv...hstgr.cloud`, `manus@agent.ai` (Manus AI bot),
  `codex`-suffix handles (VeritaXCodex), `santoshcoolhere@gmail.com` name-mismatch, and
  `prashsti_sa@ce.iitr.ac.in` initial-only-surname student emails.
- **ProfDrTan** re-surfaced (teikkheong@gmail.com) — skip; flagged bot-ish "orchestrator/board"
  account in cycle 75 (`bot@profdrtan.com`).

## Rotational state
- Broker/tooling (schwab/tradier/tastytrade/ibkr/thinkorswim) now heavily mined (~50% dup).
- Next cycle: `schwab-py`/`tradier-py` language clients p2+, `option greeks` p2, `gamma flip`,
  `unusual options activity` p2, `option order flow`, `gex dashboard`, `iron condor`,
  `covered call`, `cash secured put` retail re-sweep (fresh-created repos `created:>2026-08-20`).
