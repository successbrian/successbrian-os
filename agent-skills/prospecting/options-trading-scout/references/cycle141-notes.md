# Cycle 141 — Sep 02 2026 (cron, 15:32 UTC)

**Net-new:** 5 inserted (4 clean + 1 bad-flagged). **Total options-scout people:** 2,921 → 2,926.

## Method
- Window `pushed:>2026-09-02T10:00:00Z` (past cycle 140's last insert ~09:08 UTC; core API 0/60 so OWNER-login profile recovery unavailable — email local-part fallback only).
- Primary sweep: 19 standard options angles → 120 repos → 65 raw → `fresh=21 inserting=1`.
- Supplementary sweep: 15 strategy/ticker-specific angles (options selling, premium selling, cash secured put, nifty options, banknifty, spx options, dispersion trading, volatility arbitrage, option screener, theta decay, covered call etf, risk reversal, iron condor spy, credit spread, short strangle) → 41 repos → 22 raw → `fresh=15 inserting=3`.

## Clean inserts (4)
| id | Name | Email | Repo | How |
|----|------|-------|------|-----|
| 287447067 | Felix Radzanowski | felix.radzanowski@gmail.com | fradzano/glass-box-trading | auto (primary) |
| 287447391 | Joongi Lee | joongilee0604@gmail.com | Dlwnsrl06/dispersion-trading-strategy | auto (supp) |
| 287447392 | Viplove Gujrathi | viplove.gujrathi@gmail.com | viplovegujrathi/put-credit-spread-agent | auto (supp) |
| 287447434 | Pun Homchum | punhomchum@gmail.com | S-Homchum/BTC-Options-Pure-Jump-Modelling-Pricing-and-Hedging | manual (concatenated local-part `pun`+`homchum`) |

## Bad-flagged (1)
| id | Name | Email | Repo | Why bad |
|----|------|-------|------|---------|
| 287447390 | Nkechi Attah | nkechi.attah7@gmail.com | NkechiA/tradercalc-website | e-commerce break-even/reselling cost calculator — repo name "tradercalc" matched `trade` whitelist token, desc is "goods, shipping, insurance premium, consolidation fees" |

## Learnings

1. **E-commerce "break-even calculator" false-positive (fixed).** `NkechiA/tradercalc-website` repo
   name matched the `trade` whitelist token, but the description is a reselling break-even/cost
   calculator (goods, shipping, insurance premium, consolidation fees). Added `break-even`,
   `breakeven`, `break even`, `consolidation fee` to the blacklist in `is_repo_relevant`
   (drain_netnew_reserves.py). Verified via inline assert — `tradercalc` now rejected, real
   options repos (put-credit-spread, dispersion-trading) still pass.

2. **Core API fully exhausted at cycle start (0/60, reset ~35 min out).** OWNER-login profile
   recovery (`GET /users/{login}`) was unavailable the whole run, so all single-token handles
   fell to `recover_name_from_email` only. Marginal impact — the fresh-push pool is dominated by
   single-token/anonymous accounts anyway, and profile recovery has been secondarily rate-limited
   since cycle 139.

3. **Supplementary strategy-specific angles still yield when primary angles saturate.** Primary
   19-angle sweep gave 1 net-new; the 15 supplementary strategy/ticker angles (nifty options,
   dispersion trading, credit spread, put credit spread, premium selling) gave 2 more clean
   (Joongi Lee, Viplove Gujrathi). `dispersion-trading-strategy` and `put-credit-spread-agent`
   both have empty descriptions but unambiguous options-strategy repo names — the whitelist
   tokens (`trading`, `put`, `credit`, `spread`) carried them through correctly.

4. **Re-surfacing is now the norm.** ~20 "clean-looking" full-name candidates this cycle were
   already in DB from prior cycles (Faith Ndinda, Tom Gray, Pratyush Singh, Aditya Pandit, Luc
   Baxmann-Renard, Carlos Novo, Steve Shan, Yaqzan Ali, Oluwadamilola Oladunni, Thomas Spencer,
   Aaron Cody, Arun Castro, David Höglinger, Ritik Singh, Nagendra Kondrapu, Rishabh Bhangale,
   Martin Aasa, Shivam Verma, Daniel Boros, Finley Hillier, Ryan Luo, Wsung Ahn, Liu Xie, Joe
   McCann, Victor He, Jean Fiani, Nilay Toshniwal, Utku Kaya). The Alpaca AI Trading Agents
   Hackathon repos keep getting new commits after 10:00Z, re-surfacing in the fresh window; email
   dedup correctly blocks them all.

5. **Duplicate-person rows for `lshane1985@gmail.com` (pre-existing, no action this cycle).**
   The email is attached to 4 person rows ("Liu Xie" ×3 + "liu xie" ×1) — a name-normalization
   drift (some cycles title-cased, one didn't). Not caused by cycle 141; flagged for a future
   dedup pass.

## Pool saturation (unchanged)
87 raw candidates (65 + 22) → 36 fresh emails → 5 inserted (4 clean). Single-digit yield continues.
`github-actions[bot]` / `users.noreply.github.com` identities still dominate. The 3 auto + 1
manual-recovery inserts are the marginal yield, consistent with cycles 134–140.
