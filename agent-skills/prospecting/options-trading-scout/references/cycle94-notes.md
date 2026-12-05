# Cycle 94 Notes — Aug 27, 2026

## Result
- **10 clean net-new** (8 inserted by drain, 1 invalidated post-review, 3 manual profile-confirmed recoveries).
- DB people 2042 → 2053 raw (10 clean + 1 invalid), emails 2019 → 2030 raw.
- IDs 270510696–270510730 (drain 696–703, manual recoveries 728–730).

## Method
Clone harvest (`--filter=blob:none --no-checkout`) + GitHub search, 8 angles (per cycle-93 "next"):
- `option chain api` p5 (30), `wheel strategy options` p5 (0 = DRAINED),
  `rho vega greeks options` p3 (0 = DRAINED), `vega greeks options` p2 (30),
  `charm vanna greeks` p1 (10), `delta vega greeks` p2 (rate-limited),
  `theta vega greeks` p2 (rate-limited), `options greeks dashboard` p5 (rate-limited).
- **3 of 8 queries hit "API rate limit exceeded" again** (unauthenticated IP 69.180.172.57).
  Only 5 returned repos: 69 unique → 69 cloned → 86 candidates → 39 fresh → 8 inserted.
- YouTube supplementary angle: 41 channels → only 2 emails (Lee Lowell + Kamikaze Cash,
  BOTH already in DB). YouTube channel business emails remain CAPTCHA-hidden. EXHAUSTED.

## Clean net-new (10)
- Prajwal Ramakrishna (prajwaldr9@gmail.com, pramakrishn/express-option-chain)
- Hamza El Achouri (hamza.elachouri@gmail.com, helachouri/OptionChain)
- Ashhar Hameed (hameedbushraa9204@gmail.com, ashbushra/BlackScholesOptionCalculator)
- Grygoriy Samarin (grygoriy.samarin@gmail.com, GrishaSamarin/options-pricer)
- Sebastian Gonzalez (sebastian.gl.pv@gmail.com, sebastianglpv-afk/Black-Scholes-Options-Pricer)
- Preetansh Devpura (preetanshdevpura24@gmail.com, Preetansh24/OptionX-Hedge-Fund-Option-Pricing-Risk-Analytics)
- Arthur Teman (arthur.temannn@gmail.com, pouletsalvateur-proj/option-pricer)
- Brett Granborg (brettgranborg@gmail.com, granborg/OptionsChainAnalyzer) — profile-confirmed
- Mark Markov (mark.markov.2003@yandex.ru, markov404/AngelOneOptionChainSmartApi) — profile-confirmed
- Jon Bosque (jon.bosque.hernando@gmail.com, jonboh/ib_options_collector) — profile-confirmed

## Invalidated (1) + fixes applied
1. **Karen Yang <kyang272@yahoo.com>** — repo `kjy/MachineLearning_TensorFlow_GoogleCloudPlatform_course4_FeatureEngineering`
   is a TensorFlow/ML course project, NOT options trading. It slipped past `is_repo_relevant`
   because the `goog` ticker token in the whitelist matched `googlecloudplatform` in the repo name.
   **NEW pitfall: `goog` ticker collides with `google/googlecloud`** — REMOVED `goog` from the
   whitelist. Invalidated (status='invalid', email validation_status='invalid').

## Key findings / pitfalls (NEW — cycle 94)
1. **`goog` ticker → `google`/`googlecloud` false positive** in `is_repo_relevant` (Karen Yang).
   Removed `goog` from the whitelist ticker line. Verified with `verify_drain_functions.py` (exit 0).
   Also note `spy` could collide with `spyware`/`spying` and `nvda` with the screen-reader —
   both are already documented/mitigated, but keep an eye out.
2. **Parenthetical nickname in git name** — `Grygoriy (Grisha) Samarin` passed `normalize_name`
   (paren token "Grisha" is ≥2 alpha chars) and split into first="Grygoriy",
   last="(Grisha) Samarin". Manual fix to "Grygoriy Samarin". Consider adding a paren-strip
   to normalize_name for future cycles.
3. **`charm`/`vega` token collisions** — `charm vanna greeks` and `vega greeks options` pulled
   non-trading repos (unity-nest-utilities-client, Study-Scroll-Magic-API, floe) via the Python
   Charm CLI library and Vega JS-viz library. `is_repo_relevant` caught most; the survivors
   (Karen Yang) were caught in post-review. `vega` and `charm` are weak standalone greek tokens.

## Next cycle
- Re-run the 3 rate-limited queries: `delta vega greeks` p2, `theta vega greeks` p2,
  `options greeks dashboard` p5.
- `wheel strategy options` p5 + `rho vega greeks options` p3 are now DRAINED (0 repos) — skip.
- Try: `charm vanna greeks` p2, `option chain api` p6, `vega greeks options` p3 (expect charm/vega
  collisions — rely on is_repo_relevant + post-review).
