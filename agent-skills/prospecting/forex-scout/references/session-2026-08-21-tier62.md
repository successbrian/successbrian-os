# Forex Scout — Tier 62 (Aug 21, 2026 cron #2, ~09:52 UTC)

**Window:** `created:>2026-08-20`. Second run of the Aug 21 day (~2h after Tier 61 07:48 UTC).

## Result

7 prospects, IDs 245601227–245601233. All 7 emails passed LOWER-indexed dedup pre-check (all NEW).

| Repo | Prospect | Email | Signal |
|------|----------|-------|--------|
| eslamgouda2-web/forex-backtester. | Eslam Gouda | eslamgouda2@gmail.com | git name explicit handle+email; forex backtester |
| Behnam-ragheb/tradingview-ai-bridge | Behnam Ragheb | behnamtrader8@gmail.com | handle name + "behnamtrader" email (Persian) |
| heartaltafhussain-lgtm/tradingview-indicator-dashboard | Altaf Hussain | heart.altafhussain@gmail.com | "heart.altafhussain" email (Muslim first+surname) |
| saeedseifpour-droid/s1-market-analyzer | Saeed Seifpour | saeedseifpour@gmail.com | git name explicit "saeed seifpour" (lowercase) |
| Morayya-Jain/Quant-Trading-Bot | Morayya Jain | morayyajain@gmail.com | git name explicit "Morayya Jain" |
| AiEngineerShantel26/ai-trade-signal-lab | Shantel Jones | t3llik92@gmail.com | git name explicit "Shantel Jones"; email nickname t3llik92 (no conflict) |
| itoyjaybid/shark-tradingview-bot | Dibyajyoti Das | dibyajyotidas131186@gmail.com | random handle + authoritative email (Indian first+surname+birthdate) |

## Terms run (window created:>2026-08-20)

Batch A: eurusd, mql5, forex-bot, gold-ea, forex-signal, candlestick, backtest, tradingview, price-action, exness.
Batch B: forex, mt5, xauusd, gold, scalping, metatrader, smart-money, forex-trading, mql4, trading-bot.

**Productive (fresh repos):** forex (16), backtest (20), tradingview (9), trading-bot (20), exness (8), mt5 (5), mql5 (2), scalping (3).
**DEAD (0):** gold-ea, candlestick, mql4, price-action (all noise).

## Dry holes / skips (new this tier)

| Repo/User | Reason |
|-----------|--------|
| jjjdan/fx-pulse-bot | "anonymousjjjdan" — anonymous prefix, no name |
| tong1304/forex-alert-bot | email "kkg.2026.allnew" = throwaway/burner, no name |
| prasbudi1982/fxscanner | noreply only (68359145+prasbudi1982@users.noreply) |
| billclint193-alt/clinton-ai | "Bill Clint" = Bill Clinton pseudonym |
| monavinciofficial/fh--supervised-trading-robot- | "official" suffix + F&H company = brand account |
| Hug5563/Exness-live-signals | email "primehouseproperty2" = property company, no name |
| richmond-34/exness | "richog4421" unparseable (Rich O G? / Richmond single name) |
| aweidenfeller25-hue/pine-script-trading-indicators | "aweidenfeller25" = first INITIAL only, no full first name |
| Dianwidiawan277/Mozila | git name "Linux" + bio "Google Interface" = spam bot profile |
| mulwamuathime08-hue/D-scalping-V-8 | Kenyan surname+given, order ambiguous (Mulwa=surname, Muathime=given) — skipped to avoid wrong first/last |
| jairoimm/trading_bot | "jairo.imm" → last name "Imm" (3-char, low confidence) |
| kingsohaib619-beep/telegram-trading-bot | "king sohaib" single name, no surname |
| mohnd198766-cyber/Forex-mohnad | "mohnd" = Mohnad single name, no surname |
| didimayuynez-ui/-trading-bot | "Didi" = nickname, surname Mayuynez but first name incomplete |
| Adeshvar09/Algo-Trading-Bot | 0 commits (empty repo) |
| AbdullahAhmeeeed/quantum-trading-bot | commits = antigravity-commits@google.com + trader@quantbot.ai (AI/company emails) |

## New name inference patterns

- `eslamgouda2@gmail.com` → "Eslam Gouda" (Egyptian first+surname + digit).
- `behnamtrader8@gmail.com` → "Behnam Ragheb" (handle Behnam-ragheb + email embeds "behnamtrader").
- `heart.altafhussain@gmail.com` → "Altaf Hussain" (dot-separated, "heart" decorative prefix).
- `dibyajyotidas131186@gmail.com` → "Dibyajyoti Das" (Indian first+surname+birthdate DDMMYY).
- `t3llik92@gmail.com` → nickname email, git author name "Shantel Jones" is authoritative (no conflict — nickname doesn't map to a competing name).

## Notes for next run

- Canonical `forex`/`mt5`/`trading-bot` re-run ~2h after Tier 61 still surfaced NEW repos (forex 16, trading-bot 20). The fresh window keeps producing.
- **"official" suffix + company initial in repo (F&H) = brand account** — skip (monavinciofficial).
- **Google Antigravity AI commits** (`antigravity-commits@google.com`) now showing up in trader repos — filter on sight (AbdullahAhmeeeed/quantum-trading-bot).
- `gold` term still ~100% noise this window (Roblox MMO, goldcraft hosting, MODX, jewelry) — keep skipping.
- `s1-market-analyzer` README confirms multi-market (Iranian stocks, gold ETF, forex, crypto) — "market analyzer" desc can still be forex-relevant; check README before skipping.
