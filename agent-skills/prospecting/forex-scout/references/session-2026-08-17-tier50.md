# Forex Scout — Session 2026-08-17 (Tier 50)

**Result:** 8 prospects inserted (IDs 237732950–237732957).

## Queries run (bare single-word, `created:>2026-08-15`, sort=updated, per_page=20)

| Term | total_count | Productive? |
|------|-------------|-------------|
| forex | 63 | YES |
| mt5 | 42 | YES |
| xauusd | 32 | YES |
| smc | 29 | YES (high false-positive) |
| metatrader | 14 | YES |
| mql5 | 8 | YES |
| candlestick | 7 | marginal |
| scalper | 23 | mostly crypto/event |
| gold | 900 | mostly jewelry/Minecraft false positives |
| eurusd | 3 | marginal |

## Prospects (8)

| Repo | Prospect | Email |
|------|----------|-------|
| tejgohel/smc-ob-scanner | Tej Gohel | tejgohel.tg18@gmail.com |
| JonusNattapong/mcp-mt5 | Nattapong Tapachoom | Nattapong_Jonus@outlook.com |
| mecano87/mt5-trading-report-generator | Mohammed Ryiadh | m.readh03@gmail.com |
| xxArigatoxxx/mt5-optuna-xauusd-optimizer | Puminan Somsri | puminansomsri@gmail.com |
| MaxtheMaestro/XAUUSD-Copilot-Bot | John-Max Rose | juniormaxx1285@gmail.com |
| fransratlabala/XAUUSD-Two-Stage-AI-Trading-System | Frans Ratlabala | fransratlabala@gmail.com |
| vivekpareek1/gold-algo-trading | Vivek Pareek | vivekpareek1@gmail.com |
| ArtTheerawat/trading-dashboard | Theerawat Numtang | 68160247@go.buu.ac.th |

## Dedup skips (email already in people.emails)

- genesis.diaz@jmc.edu.ph (Gen144-D/EA-Gold-for-backtesting-and-Strategy- — "Diaz Genesis G." → Genesis Diaz)
- jonschwadron@gmail.com (jonschwadron/desk-tracker — Jonathan Schwadron)

## New content farms (filter on sight)

- `myresearchplace/*` — 4 repos all "Algorithmic trading bot for MetaTrader 5" (gold-phantom, pound-fortress, btc-tempest, yen-surge)
- `mulwamuathime08-hue/*` — 5 Deriv scalper repos (FINAL-V-DERIV-SCALPER, Deriv-Scalper-V5, Deriv-scalper-3, Deriv-Scalper-V2, DERIV-AI-SCALPER--4)

## Dry holes

| Repo | Reason |
|------|--------|
| Yoshinarium/BiDirectionalHedgingGrid | fotografika.sebastian@gmail.com — no surname (handle "Yoshinarium" mismatch) |
| osei4455/DERIV-SCALPER-BOT | handle "osei4455" vs email "marthaowusu042" MISMATCH |
| sbuespontshie-debug/forex-aggressive-scalper | "sbuespontshie" — initial-only "S" first name |
| bstoykov/eurusd | "bstoykov" — initial-only "B" + cazanovaeth crypto email |
| LoanXfer/mt5-economic-calendar | farzamsmd@gmail.com — "Farzam" no surname |
| Linzh001/tradingbot | QQ email 1171637509@qq.com, handle name |
| eternal-chronos/chronos-xauusd-algo | brand handle "Eternal-Chronos" |
| carlobedarida/trading-ea-mql5 | EMPTY clone |
| devnafiur70/XAUUSD-Signal-Generator | EMPTY clone |
| Reileen00/MQL5-Expert-Advisors | EMPTY clone |
| JasonPieterK/MT5Bot | "Jason Pieter K" — dangling initial "K", name=null, no surname |
| Only1decey/ai-forex-trading-bot | dinyerechukwuezeabata@gmail.com — unparseable 3-part Igbo |
| zwelihlejunior3-commits/goat-ea-bot | "Zwelihle Junior" — "Junior" is suffix, not surname |
| FabrizioMarceca/bot_smc_cloud | git author "122 123" + giovanni emails, handle mismatch |

## Name inference patterns (new this cycle)

- Thai email prefix → first+last: `puminansomsri` → "Puminan" "Somsri"
- Thai student-ID email (`68160247@go.buu.ac.th`) with git name "THEERAWAT NUMTANG" → git name authoritative
- Hyphenated first name: "John-Max Rose"
- Philippine surname-first git name: "Diaz Genesis G." → "Genesis" "Diaz"
- Email local-part surname ≠ git author surname: `Nattapong_Jonus@outlook.com` ("Jonus") vs git author "Nattapong Tapachoom" — git author authoritative

## Notes

- Rate limit: 10 search API calls/min unauthenticated. 5/10 got "API rate limit exceeded" when run with 2s sleep; retried with 8s sleep → OK.
- Clone throttle: 8 repos/batch with 3s sleep worked fine (no auth failures).
- Total forex-scout prospects now ~377+ (prior 356 + Tier 47/48/49 + this 8).
