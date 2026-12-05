# Forex Scout — Tier 60 (Aug 20, 2026 cron #3, ~11:35 UTC)

**Window:** `created:>2026-08-19`. Third run on the Aug 20 day (after Tier 58 07:37 and Tier 59 10:39).

## Result

7 prospects, IDs 241530983–241530989. All 7 emails passed the LOWER-indexed dedup pre-check (all NEW).

| Repo | Prospect | Email | Signal |
|------|----------|-------|--------|
| marknjorogembugua-cloud/trading-ai-bot | Mark Njoroge Mbugua | marknjorogembugua@gmail.com | Forex AI bot (README "Forex", economic_calendar.py, currency position-sizing) |
| chihaoui55/forex- | Med Chihaoui | medchihaouo@gmail.com | repo named "forex-" (Tunisian) |
| Kamanda-11y/forex-investment-platform | Sadick Mdoe | sadickmdoe949@gmail.com | EURUSD/USDJPY + crypto payments investment platform (Tanzanian) |
| Aboyo5r/Roberta-Comercios | Evhiemen Wahab | evhiemenoshiobughiewahab@gmail.com | README "Forex 📊" (Nigerian Edo) |
| faheemkhaskheli9/ml-trading-bot | Faheem Khaskheli | faheemkhaskheli9@gmail.com | Technical-indicator ML trading bot (RSI/MACD/Stoch/OBV/VPT) |
| abdiasbama0-cmd/trading-ia-bot- | Abdias Bama | abdiasbama0@gmail.com | trading-ia-bot (Burkinabe; thin README) |
| pradobrianfilip-gtr/senal-xau-trading | Brian Filip | pradobrianfilip@gmail.com | XAUUSD signal trading script (senal_trading_xauusd.py) |

## Terms run (window created:>2026-08-19)

Batch 1 (canonical re-run): forex, mt5, xauusd, mt4, scalper, metatrader, mql5, trading-bot, mt5-ea, forex-ai.
Batch 2 (fresh): xau, trading-robot, mql5-ea, mt5-expert, xauusd-ea, gold-bot, forex-scalping, mt5-bot.

**Productive (fresh repos stream in ~1h gap):** forex, mt5, xauusd, trading-bot, xau, gold-bot, mt5-bot.
**DEAD (0 results this window):** mql5-ea, mt5-expert, xauusd-ea, forex-scalping. (`mt5-expert`/`xauusd-ea` are NEW dead terms; `mql5-ea`/`forex-scalping` already on dead list.)

## Dry holes / skips (crypto → not forex; noreply; handle-only)

| Repo/User | Reason |
|-----------|--------|
| Balint90/trading-bot | Binance crypto bot → skip (crypto scout domain). "Bálint Csertán" real name but crypto. |
| suadpllana/trading-bot | binance/crypto ("Suad Pllana") → skip |
| charanbalaji2005/Trading-Bots | crypto (privy-auth, delphi) → skip |
| saifurrehman896/MT5SDK | noreply@users.noreply.github.com only; git "Muhammad Ibraheem" vs handle "saifurrehman896" mismatch |
| suraj1410/XAUUSD | noreply only, single name "Suraj" |
| Aingtea75/AurumPulse_XAUUSD | handle-only "Aingtea75" + tea33276@gmail.com, no real name (name=None) |
| Toka5846/MSNR | qwen.ai[bot] + noreply only |
| myresearchplace/yen-surge-v2 | noreply only ("USDJPY Prop Firm" desc but no email) |
| BlaqdProd/deriv-0x-trade-bot | noreply only (Deriv forex broker bot) |
| vbaldia/ai-tradingbot | purdue.edu institutional email + handle "vbaldia" name=None |
| vladilenao/My_roBot | "Vladilena O" — no surname |
| phongcop05-bot/xiu-xau, xiu-xau-xi | "xiu-xau" Vietnamese Sic-Bo gambling, NOT forex |
| moggajune-max/forex-coding-bulls, forex-and-coding-bulls | "html css" portfolio, handle-style "moggajune" |
| UniRate-API/sinatra-unirate | currency-exchange-rate API library, not a person |
| linemarguerite7-del/bot-trading-deepseek | "Line Marguerite" plausible but repo is crypto/stock DeepSeek bot — dropped (borderline) |
| parwatichoudhary909-dotcom/algo-trading-bot, Adeshvar09/Algo-Trading-Bot, Atiq-ul-Rehman/TRADING-BOT | empty clones (no commits) |

## Name inference patterns (new this tier)

- `marknjorogembugua@gmail.com` + git "Mark Njoroge Mbugua" → "Mark Njoroge Mbugua" (Kenyan, keep surname components together per existing rule).
- `medchihaouo@gmail.com` → "Med Chihaoui" (Tunisian; "Med"=Mohamed; "chihaouo" typo for chihaoui; handle "chihaoui55" confirms surname).
- `sadickmdoe949@gmail.com` + git author "unknown" → "Sadick Mdoe" (email local-part authoritative, matches gesh.katoorah rule).
- `evhiemenoshiobughiewahab@gmail.com` → "Evhiemen Wahab" (Nigerian Edo; "Oshiobughie" = middle/given name, "Wahab" surname).
- `faheemkhaskheli9@gmail.com` + git "Faheem Khaskheli" → "Faheem Khaskheli" (Pakistani; ignore "you@example.com" second author).
- `abdiasbama0@gmail.com` → "Abdias Bama" (Burkinabe).
- `pradobrianfilip@gmail.com` → "Brian Filip" (Filipino; "Prado" = middle name, "Filip" surname — flag to enricher).

## Notes for next run

- Third same-day pass still productive: canonical `forex`/`mt5`/`xauusd`/`trading-bot` re-run surfaced 7 NEW repos in the ~1h gap since Tier 59. New repos stream continuously; same-day re-runs remain worth it.
- **Crypto-vs-forex filtering:** `trading-bot` bare term surfaced 3 crypto repos (Binance) with real names — MUST verify repo content (README/feeds) before inserting; crypto-only devs go to crypto scout, not forex.
- `mt5-expert`/`xauusd-ea` → add to dead list.
