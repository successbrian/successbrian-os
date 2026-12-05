# Forex Scout — Session 2026-08-20 (Tier 58)

**Window:** `created:>2026-08-19` (first run on the Aug 20 day). 07:37 UTC.

## Result

9 prospects, IDs 241233808–241233816. All 9 emails passed the LOWER-indexed dedup pre-check (all NEW).

| Repo | Prospect | Email | Signal |
|------|----------|-------|--------|
| ajosianor-source/TriPair-FX | Joy Osianor Abu | ajosianor@gmail.com | Multi-pair forex bot (EUR/USD, GBP/USD, USD/JPY), FTMO-style risk engine, MT5 |
| iovigi/TradeAudit | Iliya Nedelchev | il.nedelchev@gmail.com | MT5 performance/discipline analyzer |
| fadiltrianwar-prog/Forex-ai-analyzer | Fadil Trianwar | fadiltrianwar@gmail.com | Web technical-analysis app |
| irfanadi1212/forex-ai-agent | Irfan Adi | irfanadi1022@gmail.com | Forex AI agent |
| dinoavelino17/mt5-lot-size-calculator | Rodino Avelino | rodinoavelino17@gmail.com | MT5 lot size calculator |
| dhixy97/lost-calculator-forex | Renaldi Anto | docca.toram54@gmail.com | Forex loss calculator |
| karanthukral1/candlestick-pattern-study | Karan Thukral | karanthukral2220@gmail.com | Candlestick pattern study |
| nkengatehnkengasong-wq/Trading-View-Pine-Script | Nkengateh Nkengasong | nkengatehnkengasong@gmail.com | Pine Script EMA/FVG futures strategy |
| geetakasimala095-bit/odisha-trading-learning | Geeta Kasimala | geetakasimala095@gmail.com | Forex/gold/crypto learning app |

## Terms run (fresh window)

- Productive: `forex` (12 repos), `mt5` (6), `xauusd` (3), `scalper` (1), `tradingview` (3), `candlestick` (1 — Karan Thukral).
- DEAD (0 relevant): `pinescript` (0 results total — NEW dead term), `exness` (noise), `mt4` (0), `gold` (jewelry/ERP/medallion noise), `smc` (homework/transcriptomics), `breakout` (games/NSE-F&O/RP2040), `hedging` (DeFi/options vol), `fibonacci` (rust homework/php generator).

## Dry holes (no real email — skipped)

| Repo/User | Reason |
|-----------|--------|
| Plitzee (CAIFormer-Studio) | Nguyen Quoc Huy — LinkedIn blog only, no public email |
| oursourceThienNV (xauusd-customer) | Nguyen Van Thien — empty repo, no public email |
| senghongh23-design (Loeun-Senghong) | Repo desc "Forex Trader & Content Creator" but empty clone, no email |
| vudo805 (XAUUSD-M1) | Clone failed, no profile name/email |
| trading1822 (Trading_Algo) | noreply@users.noreply.github.com, Users API 404 |
| abdnoor04 / Miraclesilas / DimensionWibu | noreply@users.noreply.github.com, no public email |
| agntdev/iblink-bot | agnt-platform[bot] — org bot, not a person |

## Name inference patterns (all consistent with existing catalog)

- `ajosianor@gmail.com` + git "Joy Osianor Abu" → first=Joy, last="Osianor Abu" (Nigerian, keep surname components together — matches Haseeb "Ur Rehman" rule).
- `rodinoavelino17@gmail.com` (handle `dinoavelino17`, email has extra "r") → "Rodino Avelino" — email authoritative per mismatch rule.
- `nkengatehnkengasong@gmail.com` → "Nkengateh Nkengasong" (Cameroonian, two concatenated surnames).
- `geetakasimala095@gmail.com` → "Geeta Kasimala" (Indian first+last+birthyear).
- `fadiltrianwar@gmail.com` → "Fadil Trianwar"; `irfanadi1022@gmail.com` → "Irfan Adi" (Indonesian first+last concatenated, two given names).
- `docca.toram54@gmail.com` (git "Renaldi Anto") — real name authoritative over non-matching email local-part.

## Notes for next run

- `forex` + `mt5` bare are the most reliable canonical terms on a genuinely fresh day; `xauusd`/`scalper`/`tradingview` are good secondary rotation.
- `pinescript` is now confirmed 0-results on a fresh window — add to dead list, don't re-run.
