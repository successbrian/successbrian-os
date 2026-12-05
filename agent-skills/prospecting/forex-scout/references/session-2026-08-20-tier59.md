# Forex Scout — Tier 59 (Aug 20, 2026 cron #2, ~10:39 UTC)

**Window:** `created:>2026-08-19`. Second run on the Aug 20 day (after Tier 58 at 07:37 UTC).

## Result

10 prospects, IDs 241510331–241510343. All 10 emails passed the LOWER-indexed dedup pre-check (all NEW).

| Repo | Prospect | Email | Signal |
|------|----------|-------|--------|
| anfor183/Triple-EA-PropFirm-Portfolio | Fortune Anukposi | fortuneanukposi@gmail.com | MT5 EA prop-firm risk engine (US500/USDJPY) |
| yusuftotic/xau-scraper | Yusuf Totic | yusuftotic@outlook.com | XAU/gold scraper |
| Akirakiyi/forex-telegram-trading-bot | Abdullahi Alfawzy | abdullahialfawzy@gmail.com | AI forex Telegram bot |
| Abdullahmkhtar12/mt5-scalper | Abdullah Mukhtar | abdullahmkhtar123@gmail.com | MT5 scalper |
| seiya-kumada/m5_ea_validator | Seiya Kumada | seiya.kumada@gmail.com | MT5 EA validator (JP) |
| muzammilgabol48-gif/gold-alert-bot-telegraM | Muzammil Gabol | muzammilgabol48@gmail.com | Gold alert Telegram bot |
| micheallooney123-png/gold-signal-bot | Michael Looney | micheallooney123@gmail.com | Gold signal bot (Arabic desc) |
| rudra349/Trading | Mahit Rudra | mahitrudra.y@gmail.com | Paper-trading practice |
| ahmetonurof-lab/sniper_forex | Ahmet Onur | ahmetonurof@gmail.com | MT5 SNIPER strategy port (CBDR+FVG) |
| santoshyadav87447-prog/SIOJEHDJIKI | Vinay Maurya | vinaymaurya121112@gmail.com | XAU/USDT scalp terminal (committer, not owner) |

## Terms run (window created:>2026-08-19)

Batch 1: scalping, mql5, eurusd, metatrader, trading-bot.
Batch 2: forex-signal, forex-bot, gold-ea, forex-trading, smart-money, prop-firm, price-action.
Batch 3: forex, xau, oanda, expert-advisor, ctrader.
Batch 4: xauusd, mt5, gold-trading, liquidity, ict, currency-trading.
Batch 5: backtest, trading-strategy, gold-bot, swing-trading.

**Productive:** scalping, mql5, eurusd, metatrader, trading-bot, forex-bot, forex-trading, prop-firm, forex, xau, xauusd, mt5, gold-trading, currency-trading, gold-bot.
**DEAD (0 results this window):** oanda, expert-advisor, ctrader, forex-signal, gold-ea, swing-trading. (`swing-trading` is a NEW dead term.)

## Dry holes / skips

| Repo/User | Reason |
|-----------|--------|
| kundanj2016/mql5 | empty clone, no commits |
| lazybuttrying/eurusd-fx-star-schema | profile "Doyeon Kim" but commit email `pipeline@localhost` (fake) |
| 404BrainNotFound-dev/Trading_Bot | profile "Usman Jawid" but empty clone (no email) |
| lwddcf/KLK-w9b | "KL K <3091303251@qq.com>" — QQ phone burner |
| uuora/mt5trade, jjjonbaker/Gold-Trading- | empty clones |
| arjayb/RateAlert | "R-Jay CB <arjayb.fb@gmail.com>" — initials as last name, ambiguous |
| hilljacob2163/xaukaj | handle "hilljacob" vs email `liangzhuashi358469@outlook.com` — mismatch + burner |
| schmittwilliam5662/xauhph | handle "schmittwilliam" vs email `sangjuan504209@outlook.com` — mismatch + burner |
| pelisasu/Master-XAUUSD-AI-Bot-24-7 | `pelisasaja5@gmail.com` = Indonesian slang handle, not a name |
| sanjay1812/xaurfk | single name "Sanjay", no surname |
| posu303-tech/xaut-trading-dashboard | noreply@users.noreply.github.com |
| realshoxruzchik0-create/shokh-gold-bot | `realshoxruzchik0@gmail.com` handle-style ("Shoxruz" + diminutive), unparseable |
| Buildify-UG/forex-bias-generator-<uuid> | UUID-suffixed AI farm template |

## Name inference notes

- `abdullahialfawzy@gmail.com` + git name "Akirakiyi" (handle) → Abdullahi Alfawzy (email local-part authoritative).
- `micheallooney123@gmail.com` → Michael Looney (note "micheal" misspelling in local-part; canonical spelling used).
- `ahmetonurof@gmail.com` → Ahmet Onur (Turkish; "of" suffix unexplained, "Onur" treated as surname — borderline, flag to enricher).
- `muzammilgabol48@gmail.com` → Muzammil Gabol (Pakistani first+last).
- `mahitrudra.y@gmail.com` + profile name "Mahit Rudra" → Mahit Rudra (Indian).
- `vinaymaurya121112@gmail.com` → Vinay Maurya (Indian first+last+birthdate). NOTE: repo owner is `santoshyadav87447-prog` but the committer is `vinaymaurya121112-dotcom` — attributed to the committer (email authoritative), flag as possible farm/mismatch.

## Notes for next run

- Canonical `forex`/`mt5` re-run on the SAME day as Tier 58 still surfaced fresh repos (Tier 58 ran 07:37, this run 10:39 — 3h gap). New repos stream in continuously; a second same-day pass with rotated terms is productive.
- `swing-trading` add to dead list.
- Watch the `*-prog`/`*-dotcom`/`*-png`/`*-gif` handle suffix farms — several this window (santoshyadav87447-prog, micheallooney123-png, muzammilgabol48-gif). These are auto-suggested GitHub usernames, not necessarily farms, but check commit emails for QQ/163/outlook burner signals.
