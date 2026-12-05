# Forex Scout — Tier 66 (Aug 22, 2026 cron #1, ~09:45 UTC)

**Window:** `created:>2026-08-20`. First run of the Aug 22 day.

## Result

9 prospects inserted (IDs 249781291–249781299).

| Repo | Prospect | Email | Source term |
|------|----------|-------|-------------|
| trabelsimohamed055-cmd/trend-pullback-pro | Mohamed Trabelsi | trabelsimohamed055@gmail.com | price-action |
| ahmedaly1048-alt/forextoolkit---bot | Ahmed Ali | ahmedaly1048@gmail.com | forex |
| saniaminu123/xauusd-ai-analyzer | Sani Aminu | saniaminumudallabi@yahoo.com | xauusd |
| weliton-carvalho/sistema-forex | Weliton Carvalho | weliton.cs@gmail.com | forex |
| BikashDas2000/quickbot-app | Bikash Das | newbikash85@gmail.com | trading-bot |
| ochsec/grid_trading | Christopher Ochsenreither | cochsenreither@protonmail.com | gold (grid) |
| natanbekena978-creator/northstar-fx-dashboard | Natan Bekena | natanbekena978@gmail.com | forex-trading |
| nopponkaeward-max/BreakerBlock-Indicator | Noppon Kaeward | nopponkaeward@gmail.com | indicator |
| Hossaini01/Golden-Earn | Ali Hossini | alihossiniheri001@gmail.com | gold-ea |

## Dupes caught (email lower-index pre-check — concurrent agents already inserted)

jeremybt.lee@gmail.com (Jeremy Lee), arpanpatil01574@gmail.com (Arpan Pethkar),
tarq94672@gmail.com (Tareq Alotaibi), eslamgouda2@gmail.com (Eslam Gouda),
heart.altafhussain@gmail.com (Altaf Hussain), dansilva15333@gmail.com (Dan Silva),
jakub.kubik@hrusecka.cz (Jakub Kubík). 7 of 16 first-pass candidates already duped by siblings.

## New findings

- **"Hermes Agent <hermes@localhost>" committer = LEGIT pattern.** `ochsec/grid_trading` had a
  "Hermes Agent" committer (our own agent wrote the code) ALONGSIDE the real owner
  "Christopher Ochsenreither <cochsenreither@protonmail.com>". Same as the Tier-61 "Claude Code"
  pattern — an AI-agent git-name co-occurs with the real person's email. Do NOT skip a repo just
  because an AI-agent name appears; check for a co-committed human email.
- **`liquiditywatch` = NEW content farm (Aug 22).** 14+ identical "LiquidityWatch — Tracks
  liquidity pool changes" repos from different handles (rahat27042025/mdd27392/gitgreen-dev/
  mdkingboss52/mdrocky467588/naammd517/maroof6287/mnur87268/partha27042025/rockyvai3565).
  Filter-on-sight.
- **`indicator` bare term very noisy.** Round 2 `indicator` (30) surfaced battery/keyboard/
  caps-lock/paragliding/environmental/light-intensity indicators + wedding invitations.
  Only ~2 of 30 were forex indicators.
- **`fx` bare term = 95% spam farms AGAIN** (Tier 65 confirmed) — random-name+digits handles with
  5-6 char random repo names (mooreandrea5548/fxcrtu, schmittbarbara7014/xauvwl, etc.).

## Notes for next run

- Canonical terms (forex/mt5/xauusd/gold/xau/backtest/tradingview/smc/exness) still surface fresh
  repos on a new day's window, but concurrent-agent duping is severe — expect ~50% of candidates
  already inserted by siblings within hours. Email dedup pre-check is mandatory.
- Round-2 fresh terms (mt4/forex-bot/gold-ea/forex-signal/indicator/pinescript/liquidity/
  smart-money/forex-trading/gold-trading/ea-mt5/metatrader5) mostly noise/dups; only forex-trading
  (natanbekena) + indicator (nopponkaeward) + gold-ea (Hossaini) yielded.
