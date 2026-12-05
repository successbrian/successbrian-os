# Forex Scout — Tier 53 (Aug 18, 2026 cron)

**Result:** 7 prospects inserted (IDs 237947279–237947285).

| Repo | Prospect | Email |
|------|----------|-------|
| erSU92-pixel/bot_xauusd_sniper.py | Erwan Sutisna | erwansutisna92@gmail.com |
| osuolaleolaitan494-a11y/Forex-telegram-bot | Osuolale Olaitan | osuolaleolaitan494@gmail.com |
| samuel-del/ai-trading-bot | Samuel Tessema | stessema95@gmail.com |
| natthawutjiwbangpa-glitch/gold-bot | Natthawut Jiwbangpa | natthawutjiwbangpa@gmail.com |
| cjosh4toyotas-stack/silver-bullet-backtest | Josh Hicks | cjosh4toyotas@gmail.com |
| ujjawal2003/trading-journel | Ujjawal Singh | ujjawalsingh1017@gmail.com |
| PridiL/forex-rrg-dashboard | Pridi Luprasit | luprasit.pridi@gmail.com |

## Productive bare terms (created:>2026-08-16/17)

Batch 1: `xauusd` (2) + `forex` (6) + `mt5` (1) + `gold` (30, mostly false-pos) → 4 prospects.
Batch 2 (fresh terms that worked): `liquidity` (MaxtheMaestro/XAUUSD-Copilot-Bot), `smart-money`, `prop-firm` (ujjawal2003/trading-journel + Yoshinarium/BiDirectionalHedgingGrid), `expert-advisor` (eddiehng7/XAU-Expert-Advisor = empty), `ict` (cjosh4toyotas/silver-bullet-backtest, andriiops/smc-entry-kit).

## DEAD terms this cycle (0 results)

`forex-vps` / `forex-arbitrage` / `forex-robot` / `fx-bot` / `forex-indicator` / `funded-trader` / `prop-trading` / `scalping` / `mql5` / `orderflow` / `candlestick` / `forex-signal` / `gold-ea`.

## New noise / filters

- **`ea` bare term = 1217 results, ~100% false-positive** — matches "e-a" substrings in `easy*`, `earth*`, `eating*`, plus Azure synthetic repos. Never use bare `ea`.
- **Azure CFN synthetic orgs:** `static-web-apps-testing-org` (many `synthetics-swa-*` repos) + `devhub-blue-sea-*` ("Empty Repository created by CFN"). Filter these org names.
- `ict` bare term still ~70% school ICT homework (ICT30016, ICT308, TAFE) — only 1/25 relevant (silver-bullet-backtest).

## Name inference wins

- `stessema95@gmail.com` + git "Samuel" → "Samuel Tessema" (Ethiopian, "S. Tessema" local-part).
- `erwansutisna92@gmail.com` → "Erwan Sutisna" (Indonesian, firstlast + birth year 92).
- `osuolaleolaitan494@gmail.com` → "Osuolale Olaitan" (Yoruba, first+last concatenated).
- `natthawutjiwbangpa@gmail.com` → "Natthawut Jiwbangpa" (Thai given+surname transliteration).
- `cjosh4toyotas@gmail.com` + git "Josh Hicks" → clean.
- `ujjawalsingh1017@gmail.com` + git "Ujjawal Singh" → clean.
- `luprasit.pridi@gmail.com` + handle "PridiL" → "Pridi Luprasit" (Thai; handle gives first="Pridi", surname initial L).

## Dry holes

- `rubinabibi5099/Malik-Zeshan-Forex` — channel "@malikzeshanforexsignal" but commit email rubinabibi5099@gmail.com = name/email MISMATCH (trader is "Malik Zeshan", account is someone else). SKIP.
- `ekoundip-hub/xauusd` — eko.undip@gmail.com ("Eko" + Undip university, no surname).
- `seins7439/gold-daily-reports`, `jalloul4trade/gold-data24`, `Adinaa11/goldify` — all single-name/unparseable.
- `Yoshinarium/BiDirectionalHedgingGrid` — fotografika.sebastian@gmail.com = "Sebastian" (photography brand), no surname.
- `jordanmartinek/liquidityhunter` — "Jordan Martinek" confirmed but commits are all "Kiro Agent" noreply (AI). No email.
- `decodejatin/goldmine-*` — HFT crypto engine (binance_feed.cpp), noreply email.
- `sudeshnabal45/Gold_Streamlit_app` — stock prediction, not gold/forex.
- `andriiops/smc-entry-kit` — ES/NQ futures (not forex) + 1-char surname "O.".
- `MaxtheMaestro/XAUUSD-Copilot-Bot` — John-Max Rose, already in DB (Tier 52 dup).
- `Fsociety-T/portfolio` — Taoufik Khajrou, already in DB (Tier 52).

## Notes

- Search bucket fine (10/min, 7s sleep). Core 60/hr used ~25 for Users API name resolution.
- `name=None` on ~70% of fresh accounts — email local-part inference + README/channel context remain the primary name sources.
- Total forex-scout prospects: ~482.
