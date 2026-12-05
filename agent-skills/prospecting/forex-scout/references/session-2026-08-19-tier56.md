# Forex Scout — Tier 56 (Aug 19, 2026 cron #3)

**Result:** 11 prospects inserted (IDs 238332343–238332353). Third run same day (after Tier 54 + 55).

| Repo | Prospect | Email |
|------|----------|-------|
| ibra479/forex | Ibrahim Samad | Ibrahimsamad0983@gmail.com |
| anirudhatalmale6-alt/xauusd-strategy-backtest | Anirudha Talmale | anirudhatalmale7@gmail.com |
| mubaidabutt/xauusd_systematic_study | Muhammad Ubaida Butt | mubaidabutt@gmail.com |
| monikerprivacy-byte/mm-pro-pine (+mtf-rvol-pro-v4-pine) | Shakti Tiwari | shaktitiwari715@gmail.com |
| maha-j/quant-platform | Mahadi Moussa | mahadimoussa08@gmail.com |
| khurram-haneef/UniTrade | Khurram Haneef | khurramhanee3f@gmail.com |
| Noanicko/Forex-Wickless-Candle-Telegram-Alert-Bot | Noa Josic | noa.josic@gmail.com |
| innocentmayisela-blip/hermes-trader | Innocent Mayisela | innocentmayisela@gmail.com |
| tradingmavenfx-cmd/mt5-tradingview-mcp | Rahul Edward | rhl.edward@gmail.com |
| moosaeasa77-debug/Xauusd--telgeram--bot | Moosa Easa | moosaeasa77@gmail.com |
| 1234Es/x-copy-trade-tool-demo | Esen Ureer | esenurer@gmail.com |

## Terms used (window created:>2026-08-18)

mt5, mt4, xauusd, forex, gold, tradingview, pinescript, oanda, fxcm, icmarkets, forex-api, mql5, propfirm, ea-mt5.

**Productive fresh terms:** `mt5` (8), `mt4` (1 — hermes-trader, DeepSeek MT4 agent), `tradingview` (13 → ~3 fresh: monikerprivacy pine indicators, mt5-tradingview-mcp), `oanda` (1 — x-copy-trade-tool-demo, high value), `xauusd` (10, ~6 fresh after Tier 54 dups removed), `forex` (22, ~8 fresh).

**DEAD (0 results):** `fxcm`, `icmarkets`, `forex-api`, `propfirm`. Add to dead list.

**Mostly dup:** `mql5` (4 → 3 already in Tier 54/55; only maha-j/quant-platform fresh), `ea-mt5` (2 → both dups), `gold` (30 → ~2 relevant, rest jewelry/games/mods).

## Name inference wins

- `rhl.edward@gmail.com` + git "erahul41" → Rahul Edward (rhl = consonant-abbrev of Rahul).
- `noa.josic@gmail.com` → Noa Josic (Croatian; bio "CS student at FER").
- `innocentmayisela@gmail.com` → Innocent Mayisela (Southern African first+last).
- `moosaeasa77@gmail.com` → Moosa Easa (Arabic: Moosa=Moses, Easa=Jesus).
- `esenurer@gmail.com` → Esen Ureer (Turkish; Üreer surname anglicized).
- `khurramhanee3f@gmail.com` + handle `khurram-haneef` → Khurram Haneef (email has "hanee3f" typo of haneef).
- `mahadimoussa08@gmail.com` → Mahadi Moussa (handle maha-j).
- `mubaidabutt@gmail.com` → Muhammad Ubaida Butt (git name authoritative).

## Dry holes / skips (handle-only, ambiguous, or mismatch)

- `MarbineFx/MarbineFx` — brand handle, email mmeigan12 → "Meigan" only, no surname. SKIP.
- `osiadiziafred-coder/SMC-strategy-bot` — "Osia Dizia Fred"?? unparseable. SKIP (high-value repo but no clean name).
- `bbb22233/mt5grid-releases` — "Ben" single name (ben845656001). SKIP.
- `Baxtiyor-coder2002/xauusd-telegram-bot` — handle "Baxtiyor" ≠ email "anvarovbekfx" (Anvarov Bek) mismatch. SKIP.
- `frewshfricky-lab/xauusd-apa-telegram-bot` — "Frew" + ambiguous surname ("shfricky"). SKIP.
- `Meer01Ahmed-archive/mirror--crypt0inf0--pinescript` — Miha Kralj, crypto pinescript mirror (not forex). SKIP.

## Empty repos (clone OK but zero non-noreply emails — dead)

`EdwinYinanSong/forex-trading`, `javabozorov77-stack/Forex-bor`, `javabozorov77-stack/forex-bot`, `nasrinsoun9555-hub/Learning_Forex`, `muhammad-sadiq-giki/gold-news-ai-agent-forex` (high-value desc, empty!), `ahmad3405/Linda-FX`, `nabievozodbek518-cmyk/mt5`, `mastewalloha112/mt5`, `jeremiah403/talisboyy`, `beheshtiporj-blip/Javad`, `Johnsonnyigal/ABSORPTION-CONTINUATION-STRATEGY...`, `raveendradasari/GoldPipScalping`, `sagarendait01/GoldPulse...`, `ManthanVerma381/tradingview-python`, `moeuu/tradingview-mcp`, `saians07/hydra` (clone failed).

## Notes

- `execute_code` fully functional in cron this cycle (search + clone + Users API all worked).
- Search API 10/min bucket is the real constraint — pace searches ≥7s apart or later terms silently return 0 (hit this mid-run; recovered by re-running remaining terms).
- Total forex-scout prospects: ~516 (505 prior + 11 new).
