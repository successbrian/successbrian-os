# Forex Scout — Tier 63 (Aug 21, 2026 cron #3, ~12:39 UTC)

**Window:** `created:>2026-08-20`. Third run of the Aug 21 day (~3h after Tier 62 09:52 UTC).

## Result

11 prospects inserted (IDs 245680101, 245680104–245680113). 4 more found but were
dupes (email already present from concurrent/prior runs).

| Repo | Prospect | Email | Signal |
|------|----------|-------|--------|
| africanuspanga/l-s-forex-bureau | Africanus Panga | africanuspanga@gmail.com | explicit git name + email (Tanzanian) |
| dansilva15333-create/robot-predator- | Dan Silva | dansilva15333@gmail.com | handle "dansilva" → Dan Silva (BR) |
| domsendotnet/mt5-riskguard | Dominik Fischer | dominik.fischer@me.com | git name "DSF" (initials) + first.last email authoritative |
| TAREQMALOTAIBI/Tariq-Dev | Tareq Alotaibi | tarq94672@gmail.com | git name "TAREQ M ALOTAIBI" all-caps |
| mrHeinrichh/ryo-bot-studio | Heinric Fabros | heinrichsorbaf@yahoo.com | email "heinrichsorbaf" = first + REVERSED surname ("sorbaf"="fabros" reversed) |
| mohammadreza-taziani/meta-trader-mql5-indicator | Mohammadreza Taziani | mohammadreza.taziani@gmail.com | compound Persian first + surname |
| Arpan01574/* (2 repos) | Arpan Pethkar | arpanpatil01574@gmail.com | profile name + git name agree; email "patil" differs from "Pethkar" (trust profile name) |
| aibusinesssolution2026/algotrader-forex | Marish Kumar | aibusinesssolution2026@gmail.com | git name "Marish Kumar" + business-sounding gmail |
| tanakaakiosan/forex-sentiment | Akiko Tanaka | tanakaakikomql4@gmail.com | email surname+given (JP order) + "mql4" tool suffix |
| Natsonuwayezu/prism-signal-manager | Natson Uwayezu | natson@prism.dev | handle split → Rwandan first+surname; custom-domain email |
| 0xRahim/Redone | Rahim Uddin | rahimudiin18@gmail.com | email "rahimudiin" → Rahim Uddin (Muslim first+surname) |

## Dupes (email already present — dedup pre-check worked)

- Vishav Mahala (vishavmahala005@gmail.com)
- Younes Berehizadeh (berehizadeh.younes@gmail.com)
- Tho Dinh (tho.dinh@inno.ai.vn)
- Kanelo Dipholo (kanelodipholo97@gmail.com)

## Terms run (window created:>2026-08-20)

**Productive (canonical re-runs did the heavy lifting again):** forex, mt5, trading-bot,
xauusd, scalping, tradingview, backtest, exness, metatrader, mql5.

**DEAD (0 fresh forex repos — add to dead list):** forex-ea, mt5-python, xauusd-bot,
supertrend, bollinger, macd, rsi, martingale, grid-trading, signal-bot, fx-trading,
metatrader5, forex-ai.

## New name inference patterns

- **Reversed-surname email:** `heinrichsorbaf@yahoo.com` → "Heinric" + "Fabros" (local-part
  "sorbaf" is "fabros" spelled backwards). First name runs forward, surname reversed.
- **Initials git-name + first.last email:** git "DSF" <dominik.fischer@me.com> — email
  local-part is authoritative (Dominik Fischer).
- **JP surname+given order:** `tanakaakikomql4` → "Tanaka" (surname) + "Akiko" (given) +
  "mql4" tool suffix.
- **All-caps git name:** "TAREQ M ALOTAIBI" → Tareq Alotaibi (drop middle initial).
- **Compound Persian first name:** "mohammadreza.taziani" → Mohammadreza Taziani (keep
  compound first name unsplit).
- **Email local-part ≠ profile name but first name matches:** "arpanpatil" email vs
  "Arpan Pethkar" profile — first name consistent, trust profile name (Dev Enoch pattern).

## Notes for next run

- Canonical terms (forex/mt5/trading-bot/tradingview/backtest/exness/metatrader) keep
  surfacing fresh repos even on the 3rd same-day run. Fresh-window re-run is still the move.
- All 13 "fresh untried" terms were dead — the bare-term space is nearly exhausted; stick to
  canonical + recently-productive rotation.
- Concurrent scout agents share the people_id_seq — gaps in id ranges (245680102–103) are
  other agents' inserts, NOT a failure.
