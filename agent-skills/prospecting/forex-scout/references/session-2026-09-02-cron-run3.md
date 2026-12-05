# Sep 2 2026 — Run 3: NOV-2018 + OCT-2018 Windows

## Run Metadata
- **Date:** 2026-09-02
- **Windows:** NOV-2018 (2018-11-01..2018-11-30) + OCT-2018 (2018-10-01..2018-10-31)
- **Terms:** 13 targeted terms
- **Repos processed:** 35 (after pre-filter)
- **Raw prospects:** 11
- **Net-new after dedup:** 11
- **False positives removed post-hoc:** 5
- **Final clean prospects:** 6
- **Rate-limited searches:** 6 (carry-trade/order-block/ichimoku in NOV-2018; gold-ea/scalping-bot/forex-bot in OCT-2018 — 0 viable on re-check)
- **Script exit code:** 11 (prospect count, not error)

## Window Productivity
- **NOV-2018:** 23 forex repos (tradingview=13, scalper=4, forex-bot=3, expert-advisor=2, mql5-ea=1)
- **OCT-2018:** 25 forex repos (tradingview=12, order-block=4, ichimoku=3, expert-advisor=2, scalper=2, mt4-ea=2)
- **Combined yield:** 11/35 = 31.4% raw, 6/35 = 17.1% clean

## Final Clean Prospects (6)
1. Umair Jadoon — umair@merrycode.com (MQL5 expert-advisor template)
2. Daniel Umpierrez — umpierrez@pm.me + contacto@danielumpierrez.es (tradingview scraper)
3. Joao Marcos — joaotorresmarques1@gmail.com (MQL4)
4. Ali Farahmand — ali.farahmand@gmail.com (Ichimoku_Forex)
5. Justin Bosscher — justinbosscher@gmail.com (pivots)
6. Bella Aleksander — bella.aleksander@gmail.com (ichimoku_py)

## False Positives Removed (5)
1. **Am Exp** — am.businessmail.exp@gmail.com (burner "businessmail" email, handle-derived "Am Exp")
2. **It Alex** — litanyloxes@gmail.com (from git author "It's only Alex" — phrase, not name)
3. **Kelly Molumby** — kmolumby/no-scalpers (visageBook Django social-media student project, NOT forex)
4. **Deeter Cesler** — lmp2700/no-scalpers-java (visageBook Java/React social-media student project, NOT forex)
5. **Liz Steak** — lmp2700/no-scalpers-java (same visageBook project, "Steak" joke surname)

## Root Causes & Filter Hardening
The "no-scalpers" repos are anti-ticket-scalping social-media student projects (visageBook Facebook clone). They matched `KEEP_REGEX` via the `scalper` term in the repo NAME (`no-scalpers`) and had no description/topics to trigger `SCALPER_NONFOREX_REJECT`. Fixed by adding `no-scalper` to `SCALPER_NONFOREX_REJECT`.

New filters added this run:
- `SCALPER_NONFOREX_REJECT` += `no-scalper` (anti-scalping repos)
- `SKIP_FIRST_NAMES` += `it`, `am` ("It Alex", "Am Exp")
- `SKIP_LAST_NAMES` += `exp`, `steak` ("Am Exp", "Liz Steak")
- `JUNK_EMAIL_PATTERNS` += `businessmail` (burner signal)

## Window Advancement
- **Previous:** NOV-2018 + OCT-2018
- **Next:** SEP-2018 + AUG-2018
