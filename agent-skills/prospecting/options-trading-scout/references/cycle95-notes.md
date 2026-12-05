# Cycle 95 Notes — Aug 27, 2026

## Result
- **25 clean net-new** (24 from drain + 1 manual multi-email merge).
- DB people: 2053 → 2078 raw (25 + 0 invalidated this cycle; 1 Yingdong sydney email merged into gmail row).
- DB emails: 2030 → 2056 raw.
- IDs 270514943–270514957 (first 15) + 270515199–270515208 (next 10) — IDs 270514958–270515198 occupied by parallel `oliabo-edina` cron during this run.

## Method
Clone harvest (`--filter=blob:none --no-checkout`) + GitHub search, 8 angles per cycle-94 "next":
- `delta vega greeks` p2 (30), `theta vega greeks` p2 (30) — both **DRAINED now** (handled 67→52 fresh).
- `options greeks dashboard` p5 (RATE-LIMITED), `charm vanna greeks` p2 (RATE-LIMITED), `option chain api` p6 (RATE-LIMITED).
- `vega greeks options` p3 (30), `options greeks` p3 (30), `implied volatility surface` p2 (30) — all productive.
- 5/8 queries returned 126 unique repos → 126 cloned → 157 candidates → 67 fresh → 15 inserted (cap=15 first pass).
- Second pass (cap=8): 8 inserted (incl. Yingdong Mao @ sydney — name-only merge with gmail version).
- Third pass (cap=10): 2 inserted (Nareh Avagyan, Gavin Wu). All clean.
- 3/8 queries rate-limited AGAIN (cycle 95 3-of-8 vs cycle 94 3-of-8 — same IP `69.180.172.57`).

## Clean net-new (25)
1. Pantangi Anjali (anjalipanthangi@gmail.com, Pantangianjali/derivative-pricing)
2. Vladislav Pyatnitskiy (vlad061295@yahoo.com, vladislavpyatnitskiy/derivativespy)
3. Immanuel Edunsin (edunsini@gmail.com, Imman-dot/options-greeks-calculator)
4. Riju Datta (dattarij@seas.upenn.edu, rdattafl/Options_Greek_Sensitivity_Analysis)
5. Raj Deepak (raj.deepak@gmail.com, zzzfbx2/Rogue-Options)
6. Mohamedmahmoud Elghaouth (mohamedmahmoud.elghaouth@ensae.fr, Hamoud2345/option-greeks-var-pnl)
7. Ef Papafotis (ef.papafotis@gmail.com, LinearRecession/EuroOptionsCalculator)
8. Hakim Ahmed (hakim.ahmed@student.manchester.ac.uk, Hakman21/options-pricing-tool)
9. Isaac Gong (isaacgong0311@gmail.com, isaacgong0311-hash/strikelab)
10. Hugo Guidon (hguidon@gmail.com, hguidon-hub/Options-Insight)
11. Pradeep Thallapelly (pradeepthallapelly369@gmail.com, pradeepthallapelly369/BharatAlpha-AI-Trading-Engine)
12. Aditi Seshadri (aditi.seshadri@gmail.com, aditiseshadricodes/QuantProjects)
13. Gloria Nkum (gnkum202@gmail.com, Gloria11242/trinomial-option-pricing)
14. Riya Tiwari (anilendu007@gmail.com, anilendu007/Black-Scholes-Options-Pricing-Library)
15. John Stavale (johnstavalewarren@gmail.com, johnstavale/vol-surface)
16. Shubham Oza (shubham.oza@utdallas.edu, ShubhamOzza/quant-volatility-surface-svi-ssvi)
17. **Yingdong Mao** (yingdongmao@gmail.com PRIMARY + yingdong.mao@sydney.edu.au secondary; yingdongmao/Implied-Volatility-Surface) — 1 person, 2 emails
18. Uwa Osagie (uwa.osagie@aol.co.uk, Slopingtime/vol-surface) — handle recovery
19. Sérgio da Cunha Sobral (sergiocsobral@gmail.com, scsobral/spx-ivs-hybrid-ml) — 3-word name
20. Alexsey Chernichenko (chernichenko97@gmail.com, StarStrider23/Implied-Volatility-Surface-and-Model-Calibration)
21. Sheikh Babar Ali (boygraphs@gmail.com, baxsm/volsurface) — 3-word name
22. Pratham Sayam (prathamsayam3@gmail.com, pratham-sayam/neural-volatility-surface-forecaster)
23. Nareh Avagyan (narehavag@gmail.com, Nareh-Avag/neurovol)
24. Gavin Wu (gavin686868@gmail.com, gavinwunz/volsurface)
25. [Yingdong Mao Sydney secondary email merged into #17 — same person row]

## Invalidated / merged (1)
- **Yingdong Mao @ sydney** (yingdong.mao@sydney.edu.au, id 270515200) — DUPLICATE of #17 Yingdong Mao @ gmail (different email, same person). Marked `status='invalid'`, secondary email added to row 270515201. **NEW pitfall: drain script does NOT cross-email name dedup** — caught manually post-pass.

## Key findings / pitfalls (NEW — cycle 95)
1. **Drain cap=15 + 3-pass insert pattern** — When `fresh > cap`, run multiple passes (cap=8, cap=10) to drain the queue. The drain script doesn't fail; it just truncates at cap. Verified by checking `inserting=N` line in drain log.
2. **Multi-email same-person not auto-deduped by name** — Yingdong Mao had TWO entries (gmail + sydney.edu.au) both as "Yingdong Mao" in the same repo's commit log. Drain inserted both as separate person rows. Manual merge needed: keep gmail as primary (more portable), add sydney as secondary email, set sydney person row to `status='invalid'`. **FIX: pre-pass name dedup** — for each pair in `to_insert`, check if first+last matches an already-inserted row; if yes, add the new email as secondary instead of creating a new person. (Cycle 95 didn't have this fix in place yet.)
3. **Rate-limiting on cycle-94 same 3 queries** (`options greeks dashboard`/`charm vanna greeks`/`option chain api`) — IP `69.180.172.57` is consistently throttled. The replacement angles (`vega greeks options` p3, `options greeks` p3, `implied volatility surface` p2) DID work — these are the new frontier.
4. **3+ word names pass** normalize_name with `last_name = full remaining string` — Sérgio da Cunha Sobral and Sheikh Babar Ali landed cleanly. Need to be careful with single-part names that include diacritics (Sérgio).
5. **`delta vega greeks` p2 + `theta vega greeks` p2 still productive** — 30 repos each, gave 5+ clean recoveries. Re-mining these p2 again is now mostly drain (handled 67→52 fresh drop). Cycle 96 should skip them.

## Next cycle
- Re-run the 3 rate-limited queries: `options greeks dashboard` p5, `charm vanna greeks` p2, `option chain api` p6.
- `delta vega greeks`/`theta vega greeks` p2 are now DRAINED — skip.
- Try: `vega greeks options` p4, `options greeks` p4, `implied volatility surface` p3, `option chain api` p7.
- Fix the drain script to do name-dedup across the fresh pool (avoid Yingdong double-insert).
