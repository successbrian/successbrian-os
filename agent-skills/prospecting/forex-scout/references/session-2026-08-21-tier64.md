# Forex Scout — Tier 64 (Aug 21, 2026 cron #4, ~14:00 UTC)

**Window:** `created:>2026-08-20`. Fourth run of the Aug 21 day (~1.5h after Tier 63 12:39 UTC).

## Result

7 prospects inserted (IDs 245872211–245872217). 9 candidates found but were dupes
(email already present from concurrent scout agents mining the same window).

| Repo | Prospect | Email | Tags | Signal |
|------|----------|-------|------|--------|
| jeremlee/forex_discord_bot | Jeremy Lee | jeremybt.lee@gmail.com | forex,trading,developer | first.last+middle email (jeremybt.lee) |
| jairoimm/trading_bot | Jairo Imm | jairo.imm@gmail.com | forex,mt5,developer | MT5+Python EA, Spanish README |
| ozornnamdi02ja-en/danlozy | Nnamdi Ozor | ozornnamdi02ja@nsuk.edu.ng | forex,trading,developer | Nigerian surname+given order in email |
| inikaprakash/Backtest-a-Simple-Trading-Strategy | Inika Prakash | ip4717@outlook.com | forex,trading,backtest | initials email (ip4717) matches handle |
| Ja-k-ub/xau-trenazer | Jakub Kubík | jakub.kubik@hrusecka.cz | forex,xauusd,developer | XAU/USD training PWA, Czech |
| kmathewjason/ChronoTrade | Jason Mathew | jkmathew25@gmail.com | trading,quant,developer | LOB sim + TradingView dashboard |
| Searchideas/quant-trading | Jin Yao | taijinyao1996@hotmail.com | trading,quant | factor backtest |

## Dupes (concurrent agents already inserted — dedup pre-check worked)

- eslamgouda2@gmail.com (Eslam Gouda)
- saeedseifpour@gmail.com (Saeed Seifpour)
- morayyajain@gmail.com (Morayya Jain)
- dibyajyotidas131186@gmail.com (Dibyajyoti Das)
- tshabalalaseth17@gmail.com (Seth Tshabalala)
- aliceleismannescola@gmail.com (Alice Leismann)
- behnamtrader8@gmail.com (Behnam Ragheb)
- heart.altafhussain@gmail.com (Altaf Hussain)
- t3llik92@gmail.com (Shantel Jones)

## Terms run (window created:>2026-08-20)

**Productive:** forex (28), mt5 (9), trading-bot (30), xauusd (4), tradingview (11),
exness (14), metatrader (5), mql5 (4), xau (15), backtest (30). Canonical re-run is STILL
surfacing fresh repos on the 4th same-day run.

**DEAD (0):** mt4, candlestick, prop-firm.

## New dry-hole / name patterns

- **`heart.altafhussain@gmail.com`** → "Altaf Hussain" (prefix "heart" + first.last; "heart" is noise).
- **`tshabalalaseth17@gmail.com`** → "Seth Tshabalala" (Zulu surname+given order).
- **`bssrao.805@gmail.com`** + handle "Suman8055" → MISMATCH (email = "B S S Rao" initials+surname,
  handle = "Suman") → skip per name/email-mismatch rule.
- **`dian_olda@proton.me`** + handle "Dianwidiawan277" → MISMATCH (handle = "Dian Widiawan",
  email local = "dian_olda", git name = "Linux") → skip.
- **`aliceleismannescola@gmail.com`** → "Alice Leismann" (trailing "escola" = Portuguese "school",
  appended noise, not part of name).
- **Malformed commit email** (`haurushaurus48gmail.com`, `shivamyadavaiml` — no @ / no domain) → skip.
- **`.local` git email** (`thanaatupp@Thanawits-MacBook-Pro.local`) → unreachable, skip.

## Notes for next run

- **Concurrent scout agents are active** — ~half of all prospects found this run were already
  inserted by siblings within the same ~1.5h window. Email-based dedup pre-check (via
  `idx_emails_lower_email`) is now catching 5-9 dupes per run. Expect diminishing unique yield
  on same-day re-runs as the window saturates.
- GitHub search bucket (10/min) was exhausted by concurrent agents mid-first-batch (403 after
  4 terms) — the find→clone loop recovers by waiting ~1min and re-running; search exhaustion is
  NOT a blocker.
- Canonical terms still the move; fresh-term space confirmed near-exhausted (candlestick/prop-firm
  now 0).
