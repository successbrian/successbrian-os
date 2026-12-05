# Cycle 93 Notes — Aug 27, 2026

## Result
- **10 clean net-new** (12 inserted, 2 invalidated post-review).
- DB people 2030 → 2042 raw (10 clean + 2 invalid), emails 2007 → 2019 raw (10 clean).
- IDs 270211910–270211921.

## Method
Clone harvest (`--filter=blob:none --no-checkout`) + GitHub search, 8 angles (per cycle-92 "next"):
- `option chain api` p5, `wheel strategy options` p5, `rho vega greeks options` p3,
  `vega greeks options` p2, `options greeks dashboard` p4, `delta vega greeks` p1,
  `theta vega greeks` p1, `charm vanna greeks` p1.
- **4 of 8 queries hit "API rate limit exceeded" (unauthenticated IP 69.180.172.57)**
  — only `options greeks dashboard` p4, `delta vega greeks` p1, `theta vega greeks` p1
  returned repos (67 total → 67 cloned → 71 raw candidates → 39 fresh → 12 inserted).
- The rate-limit is per-IP/per-minute on search; deeper pages (p5) + greek rotation p1
  partially throttled. Next cycle: sleep 8-9s between searches OR rotate the failed queries.

## Clean net-new (10)
- Joshua Karat (joshua.karat@kcl.ac.uk, joshuakarat/options-pricing-dashboard) — KCL academic
- Mohammed-Amine Jellil (mohammedaminejellil@gmail.com, AmineJellil/Quantitative-Pricing-Risk-Tool)
- Matvei Shaposhnikov (matshaposhnikov@gmail.com, matsha2266/options-dashboard)
- Raunak Ahmed (raunakahmed777@gmail.com, raunak7777/QuantOps-options-engine)
- Vijith Velamuri (velamurivijith@gmail.com, Vbros123/options-analysis)
- Tasriful Kabir (tashrifulkabir34@gmail.com, tashrifulkabir34-lang/bs-options-pricer)
- Shreyansh Jain (shreyanshjain.cse@gmail.com, SJ-1302/Options-Pricing-Greeks-Dashboard)
- Mayank Srivastava (srivastavamayank2005@gmail.com, Mayank98762/Options-Pricing-and-Greeks-Dashboard-2)
- Hansen Fan (hzfan@mit.edu, hansenfan/Black-Scholes-Pricing-Model) — MIT academic
- Anabeatriz Beja (anabeatriz.beja@gmail.com, anabeatrizbeja/Basket-Options-Code)

## Invalidated (2) + fixes applied
1. **Algorithm Alchemist <algorithm.alchemist.69@gmail.com>** — git name was a handle
   ("Algorithm Alchemist"), email local-part is a handle too (`algorithm.alchemist.69`).
   Both words are non-name-like; passed normalize_name because neither token was blocked.
   **NEW pitfall: two-word handle/brand git names with a handle email can pass the token
   filter** — added `alchemist` to the surname reject set. Invalidated.
2. **Tarunsharma Org <tarunsharma.org@gmail.com>** — single-token git handle "tarunsharma",
   recover_name_from_email split the dotted local-part "tarunsharma.org" → "Tarunsharma Org".
   Surname "Org" is a leaked email token (same class as cycle-92 "Itsm").
   **NEW pitfall: `.org` (and other TLD-ish tokens) leak into the surname** when the local-part
   ends in a dot-segment that isn't a name — added `org` to the surname reject set. Invalidated.

## Next cycle
- Re-run the 4 rate-limited queries: `option chain api` p5, `wheel strategy options` p5,
  `rho vega greeks options` p3, `vega greeks options` p2, `charm vanna greeks` p1.
- Fresh greek rotation: `delta vega greeks` p2, `theta vega greeks` p2, `charm vanna greeks` p2.
- Consider `options greeks dashboard` p5 (still yielding — 30 repos this cycle).
