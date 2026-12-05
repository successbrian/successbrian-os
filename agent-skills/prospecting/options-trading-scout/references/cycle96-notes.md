# Cycle 96 Notes — Aug 27, 2026

## Result
- **29 clean net-new** options-trading prospects added to `people.people` + `people.emails` (source=`options-scout`).
- DB people: 2090 → 2119 raw (29 net-new from cycle 96).
- DB emails: 2074 → 2103 raw (29 net-new from cycle 96).
- IDs 271034378–271034382 (5 auto-inserted) + 271034730–271034737 (8 description-augmented) + 271034814–271034829 (16 manually curated).
- Status: 13 already flipped `new→enriched` by the live enrichment loop (verified 17:35 UTC) — all 29 have `primary_email IS NOT NULL`, all 29 have `options_trading` tag, all 29 have email-row count = 29.

## Method
Two-phase harvest (clone → drain → manual curation):

### Phase 1 — Clone harvest
Wrote `scripts/harvest_cycle96.py` — reuses `drain_netnew_reserves.py`'s `is_repo_relevant`, `is_valid_email`, `recover_name_from_email`, `normalize_name` filters via `importlib`. 10 search angles × 3 pages each:
- `options greeks dashboard` p1-3
- `charm vanna greeks` p1-3 (cycle 95 rate-limited retry)
- `option chain api` p1-3
- `options greeks` p1-3
- `vega greeks options` p1-3
- `implied volatility surface` p1-3
- `svi calibration options python` p1-3
- `volatility surface svi` p1-3
- `options skewness python` p1-3
- `greek gamma exposure python` p1-3

→ 360 API repos, 181 cloned+logged, 150 unique emails in `/tmp/options_scout_cycle96_netnew.json` (~58% dup against the live DB).

### Phase 2 — Drain + curated manual pass
1. **Auto-drain (cap=15)**: 5 inserted (Mengren Mann, Jack Templeton, Sam Sathiaraj, Francesco Dambra, Saksham Yadav). All 5 have repo names with options keywords (e.g. `options-pricing-engine-black-scholes-binomial-monte-carlo`, `Vol_Surface_Fitter_SPY`, `spy-iv-surface`, `Option-Market-Mechanism`, `CNN-Convolutional-Neural-Network-for-Implied-Surface-Volatility-Mapping`).
2. **Description-augmented (cap=15)**: 8 inserted. **NEW pitfall discovered**: the drain's `is_repo_relevant(repo, email)` only checks the REPO NAME for options keywords, NOT the description. Repos like `vibhastallapalli/black-scholes` (desc: "Live Black-Scholes options pricing dashboard"), `MarketDataApp/sdk-py` (desc: "options market data"), `bobwrd/one_book` (desc: "mixed book of equities and options"), `crsvt/sensi-stream` (desc: "options chain streaming"), `ykflow/pydsm` (desc: "Implied Volatility Surface modeling") all fail the repo-name filter even though their descriptions clearly indicate options trading. Fix: pre-augment the `repo` field with description keywords via `/tmp/options_scout_cycle96_augmented.json` → drain passes them.
3. **Manual curation (cap=15 + cap=10)**: 16 inserted. **NEW pitfall #2**: many single-token git handles (`prashsti29`, `camilleetienne92190-lgtm`, `louisvanlaer`) have email local-parts that recover full names (`prashsti_sa@` → "Prashsti Sa", `camille.etienne92190@` → "Camille Etienne", `louis.vanlaer1@` → "Louis Vanlaer"). The drain's `recover_name_from_email` only handles `first.last` with 2 segments; for 3-segment dotted local-parts (`camille.etienne92190` → first=etienne? first=last=camille) and `_`-separated local-parts (`prashsti_sa` → first=prashsti, last=sa) it falls through. **Fix needed in `drain_netnew_reserves.py` `recover_name_from_email`**: try 3-segment dot-split, `_`-split. Manually curated 19 candidates with the pattern, drain inserted 16 (3 SKIP'd by repo filter: `isaacmarchand/O_Research` failed keywords, `Ishaan`/`Vignesh` single-token names couldn't be recovered from the email — Vignesh was already in DB from prior cycle anyway).
4. **Final drain (cap=0)**: 0 left. All 19 curated candidates drained.

## Net new (29)
1. Mengren Mann (mengren1942@gmail.com, mengrenman/options-pricing-engine-black-scholes-binomial-monte-carlo)
2. Jack Templeton (jacky.nacky.noodle@gmail.com, JTempletoni/Vol_Surface_Fitter_SPY)
3. Sam Sathiaraj (sam.sambathkumar7@gmail.com, samsathiaraj/spy-iv-surface)
4. Francesco Dambra (dambra.francesco17@gmail.com, FrancescoDambra/Option-Market-Mechanism)
5. Saksham Yadav (ymosam18@gmail.com, ymosam18-cmd/CNN-...Implied-Surface-Volatility-Mapping)
6. Vibhas Tallapalli (vtallapa@uwaterloo.ca, vibhastallapalli/black-scholes) — UWaterloo, Black-Scholes dashboard
7. Arin Jain (arinjain.mail@gmail.com, bobwrd/one_book) — options risk dashboard
8. Lucas Giordano (dev03@marketdata.app, MarketDataApp/sdk-py) — MarketDataApp SDK team
9. Luca Mitas (dev02@marketdata.app, MarketDataApp/sdk-py) — MarketDataApp SDK team
10. santiago guichard (developers@marketdata.app, MarketDataApp/sdk-py) — MarketDataApp SDK team
11. Crsvt Dev (crsvt.dev@gmail.com, crsvt/sensi-stream) — Sensibull options chain streaming
12. Prakhar Agnihotri (rounak316@gmail.com, crsvt/sensi-stream) — Sensibull options chain streaming
13. Yonas Khanna (yonas.khanna@gmail.com, ykflow/pydsm) — Implied Volatility Surface modeling
14. Prashsti Sa (prashsti_sa@ce.iitr.ac.in, prashsti29/NIFTY-50-Implied-Volatility-Surface-Reconstruction) — IIT Roorkee
15. Camille Etienne (camille.etienne92190@gmail.com, camilleetienne92190-lgtm/vol-surface-calibrator) — France
16. Louis Vanlaer (louis.vanlaer1@gmail.com, louisvanlaer/vol-surface-qa) — vol surface QA
17. Kush Behl (kushbehl06@gmail.com, superkush06/vol-surface)
18. Sky Wong (wongskyly7@gmail.com, sky040212/Option-Volatility-Surface-Builder)
19. Hassan Khalfan Dahhou (odahou89@gmail.com, dahhou147/Multi-Greeks-Hedging-Engine) — greeks hedging
20. Xiong Chen (rchrdxiong@gmail.com, rixiong27/Volatility-Surface)
21. Laurenz Bougan (laurenzbougan6@gmail.com, lbougan/vol-surface)
22. Harkirat Buttar (hkbuttar@uchicago.edu, hkbuttar/voledge) — UChicago, vol edge
23. Karan Shah (kanshah43@gmail.com, ks-mathematics/Modelling-Volatility-Surfaces-for-Option-Pricing)
24. Gonzalo Gallego Toscano (gonzalogt2005@gmail.com, Gonzalo-GallegoToscano/svi_volatility_surface)
25. Thomas Quinn (tq3435@gmail.com, Thomas-quinn7/options-toolkit)
26. Alex Rib (r.alexandre94@gmail.com, Alex-Rib/implied-vol-surface-calibration)
27. Sidharth Bbani (sbbani9@gmail.com, Sidharth0627/implied-vol-analyzer)
28. Marc Yak (zkmarc@proton.me, yodablocks/deribit-options-flow) — Deribit options
29. Hamid Doostparast (doustparast@um.ac.ir, doostparast/European-Option) — U Mashhad (Iran)

## Invalidated / merged (0)
None — all 29 had unique first+last and unique emails (post-dedup). 2 candidates SKIP'd in the curated list: Ishaan (single-token, no email-local recovery) and Vignesh (already in DB from prior cycle 65+).

## Key findings / pitfalls (NEW — cycle 96)

1. **Repo-relevance filter only checks REPO NAME, not description** (NEW — cycle 96). The drain's `is_repo_relevant(repo, email)` accepts a single repo-text arg and lowercases it, then checks the whitelist against `repo_lower`. Repos like `vibhastallapalli/black-scholes`, `bobwrd/one_book`, `MarketDataApp/sdk-py`, `crsvt/sensi-stream`, `ykflow/pydsm` have perfectly options-related descriptions but generic names that lack the whitelist keywords. **Quick fix used**: pre-augment the `repo` field in the netnew.json with description keywords (`vibhastallapalli/black-scholes black-scholes options pricing`). **Better fix for next cycle**: update `drain_netnew_reserves.is_repo_relevant` to accept a `desc=` keyword and check both, OR change the harvest script to write a richer `repo` field that always includes the description snippet.

2. **`recover_name_from_email` doesn't handle 3-segment dotted local-parts or `_`-separated local-parts** (NEW — cycle 96). Candidates `camille.etienne92190@gmail.com` (3 segments) and `prashsti_sa@ce.iitr.ac.in` (`_`-separator) and `louis.vanlaer1@gmail.com` (2 segments + trailing digit) all had recoverable real names that the drain silently dropped. **Fix needed in `drain_netnew_reserves.recover_name_from_email`**:
   - For `.`-separated: try first 2 segments (skip trailing numbers); try first + last with `_`-separator
   - For `_`-separated: split on `_`, take first 2 alpha parts
   - Strip trailing digits from individual segments before validating alpha

3. **Single-token names with descriptive repos and good emails are recoverable but require 3+ segment parsing** (NEW — cycle 96). Example: `camilleetienne92190-lgtm` (git name) + `camille.etienne92190@gmail.com` (email) → "Camille Etienne". The drain's current logic returns the raw handle unchanged. The harvest script tried to recover via `recover_name_from_email(name, email)` but the drain's recover function doesn't handle this pattern.

4. **Two-phase drain (description-augmented + manual curated) is now the productive pattern** (NEW — cycle 96). Pure automated drain got 5/29; description-augmentation got 8/29; manual curation got 16/29. The remaining 88 of the 150 harvest candidates are blocked by the strict repo-name filter. **For cycle 97, broaden the drain's `is_repo_relevant` to check description** to eliminate the manual curation step.

5. **All 13 'enriched' status flips happened in <2 min after insert** (CONFIRMED — cycle 85 pitfall). The live enrichment loop is fast. Stable invariants for verification: `count(*) WHERE id BETWEEN <min> AND <max>`, `primary_email IS NOT NULL`, `tags @> ARRAY['options_trading']`, `count(*) FROM people.emails WHERE person_id BETWEEN <min> AND <max>`.

## Next cycle
- **Patch `drain_netnew_reserves.py`** to:
  - Add `desc` parameter to `is_repo_relevant()` and check both repo_name + desc for whitelist keywords
  - Extend `recover_name_from_email()` to handle 3-segment dotted local-parts and `_`-separated local-parts with trailing digit stripping
- **Re-run cycle 96's harvested netnew.json** with the patched drain — should recover 5x more (description-augmented 8 + manual-curated 16 + the SKIP'd Ishaan/Vignesh + 88 currently blocked).
- **Cycle 97 angles**: continue with `implied volatility surface` p4+ (vol-surface repos are GOLDMINE), `svi calibration options` p3+ (newer frontier), `vega greeks options` p5+. De-prioritize `options greeks dashboard` / `charm vanna greeks` (mostly mined at 3 pages).
- **Watch rate-limiting** on IP `69.180.172.57` — sleep 9s between search calls (verified working in this cycle).
- **Direct Dutch/Belgian/etc. European options repos** could be a niche angle (`Camille Etienne` France, `Hassan Khalfan Dahhou` Morocco) — try `European option`/`deribit options`/national-language angles.
- **Iranian academic options repos** (Hamid Doostparast, U Mashhad) — `Persian option pricing` / `Iran option pricing` could be a 5-10 yield angle next cycle.
