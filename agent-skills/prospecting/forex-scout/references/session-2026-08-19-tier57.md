# Forex Scout — Tier 57 (Aug 19, 2026 cron #4, ~15:41 UTC)

**Result:** 6 prospects inserted (IDs 238370996–238371001). Fourth run same day (after Tiers 54/55/56).

| Repo | Prospect | Email |
|------|----------|-------|
| crissz-cmd/GoldScalperEA | Nathanael Susanto | nathanaelsusanto1611@gmail.com |
| dedanondiek68-tech/FOREX-HUB | Dedan Ondiek | dedanondiek68@gmail.com |
| abedomran/xau-eur-smc-dashboard | Abed Omran | abedomran@hotmail.com |
| katlegosebi2215-cpu/ICT-SMC-Pro | Katlego Sebi | katlegosebi2215@gmail.com |
| mulwamuathime08-hue/Deriv-scalper-file-V-8 | Mulwa Muathime | mulwamuathime08@gmail.com |
| abhivishwas4-web/XAUUSD-SMC-AI-TRADING-BOT | Abhi Vishwas | abhivishwas4@gmail.com |

## Terms used (window created:>2026-08-18)

Batch 1 (fresh veins): eurusd, liquidity, price-action, candlestick, scalper, mql4, forex-trading, gold-ea, gold-bot, trading-robot.
Batch 2: gold-scalper, forex-ml, currency-pair, mt5-ea, ctrader, hedging, forex-robot, gold-trading-bot.
Batch 3: forex-news, trade-copier, ea-mt4, mt5-bot, forex-dashboard, xauusd-bot, gold-ea-mt5, forex-signal.
Batch 4 (re-run of canonical to catch NEW Aug-19 repos): forex, mt5, xauusd, gold, smc, scalping, smart-money, exness.

**Productive fresh terms:** `scalper` (3 → GoldScalperEA/New-gold-scalper/Deriv-scalper), `candlestick` (candlepredictor/footprint-trader), `forex-trading` (news-driven-forex-trading-bot), `gold-ea`/`mt5-ea` (TrendMatrixEA), `ctrader` (cTrader-Price-Level-cBot, trading-risk-manager). Batch-4 re-run was high value — caught 6 fresh Aug-19 repos (Dedan Ondiek FOREX-HUB, Ahmad Hanif, Katlego Sebi, etc.) that the morning tiers hadn't seen yet.

**DEAD (0 results):** mql4, forex-ml, currency-pair, forex-robot, gold-trading-bot, trade-copier, ea-mt4, mt5-bot, forex-dashboard, gold-ea-mt5. Add to dead list.

**Saturation signal:** 6 of my initial 12 candidates (Mahendra Manthena, Tayyab Nazir, Arad Shirazi, Thai Pham, Christopher van Vuuren, Ahmad Hanif) were ALREADY in DB — inserted by earlier tiers today or a parallel run. Dedup by email (lower-index point query) BEFORE cloning deep is now mandatory; 3 tiers/day + this is ~4 runs/day on the same window.

## Name inference wins

- `nathanaelsusanto1611@gmail.com` + git name "Chriss" (handle) → Nathanael Susanto (Indonesian; email local-part authoritative over nickname git name).
- `dedanondiek68@gmail.com` → Dedan Ondiek (Kenyan Luo first+last).
- `abedomran@hotmail.com` → Abed Omran (Arabic first+last).
- `katlegosebi2215@gmail.com` → Katlego Sebi (South African first+last).
- `mulwamuathime08@gmail.com` → Mulwa Muathime (Kenyan Kamba first+last, concatenated).
- `abhivishwas4@gmail.com` → Abhi Vishwas (Indian; "Abhi" short-form first + "Vishwas" surname).
- `pnhongthai098@gmail.com` + git "Pham Nguyen Hong Thai" → Thai Pham (Vietnamese family=Pham, given=Thai; ALREADY in DB — dup).

## Dry holes / skips (this cycle)

- `samalejos/SMC` — Claude <noreply@anthropic.com>, AI-generated. SKIP.
- `VirginiaVo/FXCal`, `Nao078/ukanomitama-trader.v1` — noreply-only commits, no personal email. SKIP.
- `Redpilla77/konfluensi-xauusd` — email `zeephilosophy77@gmail.com` is handle-style, not a name. SKIP.
- `amir1223179/gold-journal` — name/email MISMATCH: git "Amir.taj" vs email "aryamehr.at@gmail.com". SKIP.
- `maltrehao/gold-outlook-skill` — name "Haoyu-Lei" but email `crisp.30.granite@icloud.com` = Apple Hide My Email relay. SKIP.
- `paras-jain01/Trading-Scalping` — profile "Paras Jain" but commits are fake `parasjain@example.com` + `lewis@jackson.ventures` + `tradesdontlie`. SKIP (no clean personal email).
- `sebasnelarredondo-ops/radar-smart-money` — "sebasnelarredondo" = Sebas+Nel mashed, ambiguous first name. SKIP.
- `jorkan2002/OmniForexPairs` — profile name "Jorkan2002" = handle, no real name. SKIP.
- `faizalichsan/Stockity-bot`, `floydhk/mt5` — empty clones (no commits). SKIP.
- `smattll/forexbot` — `smattll2005@gmail.com` unparseable (handle+year). SKIP.
- `edhedha500-cloud/trading-risk-manager` — `edhedha500@gmail.com` unparseable. SKIP.
- `mrdemsxcjay-art/Forex-signal-` — `forex-signals <local@dev>` fake. SKIP.
- `eraseredraw/TS_v1.0.0`, `ameer1996112/rd-liquidity-strategy-core` — noreply/empty. SKIP.

## Notes

- Total forex-scout prospects: ~522 (516 prior + 6 new).
- Search API 10/min bucket confirmed still the constraint; pace ≥7s between searches.
- `execute_code` (urllib + subprocess git clone) fully functional in cron — no need for browser.
