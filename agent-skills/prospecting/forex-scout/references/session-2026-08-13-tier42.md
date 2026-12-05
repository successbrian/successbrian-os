# Forex Scout — Session Aug 13, 2026 (Tier 42, cron #3, 12:27 CDT)

**Method:** Continued BARE single-word GitHub query rotation. `created:>2026-08-12` window (same day, still fresh). Terms this cycle: breakout/priceaction/daytrading/swingtrading/marketmaker/fvg/bostrend/mql5-ea/xauusd-bot/gold-bot/supply-demand/ict-trading + pinescript/tradingview-strategy/smart-money/orderblock/gold-trading/currency-trading/fx-trading/smc-strategy/forex-trading + mt5-ea/forex-indicator/forex-robot/gold-ea/fx-bot/trading-robot/mt5-bot/ea-trading.

**Prospects found: 9** (DB IDs 236638252–236638260)
**Total forex-scout DB: 387 (was 378)**

## Productive Repos

| Repo | Prospect | Email |
|------|----------|-------|
| `1r0m3r0/mql5-ea` | Israel Romero Apo | israel.romero.apo@gmail.com |
| `ali1386zx/gold-bot` | Ali Heydari | alihidre29@gmail.com |
| `subhashdipika-cell/CryptoAgent` | Subhash Sharma | subhash.dipika@gmail.com |
| `fbattig/forex-algo-trading` | Felix Battig | fbattig@yahoo.com |
| `trishatjokro/fx-carry-alpha-audit` | Trisha Tjokrosapoetro | ttjokros@usc.edu |
| `aaravxsingh15/Adaptive-Forex-Trade-Decision-Algorithm` | Aarav Singh | rehunter3502026@gmail.com |
| `reihnxx/ea-smc-gold` | Reihan Hafidz | reihanhafidz2@gmail.com |
| `nishanthabanda4-design/team-fx-bot` | Nishantha Banda | nishanthabanda4@gmail.com |
| `yackenieball21-jpg/Trading-Robot` | Yackenie Ball | yackenieball21@gmail.com |

## Dry Holes (Tier 42)

| Repo | Reason |
|------|--------|
| `danieljoseph6474/fvgnji` | Handle "danieljoseph6474" vs email "xichang758346@outlook.com" name/email MISMATCH |
| `witcher51gamer-ctrl/Gold-trading-bot-` | Handle-only + handle email `witcher51gamer@gmail.com` |
| `gitfath/terminal-macro-gold` | Handle + random email `ciferulquiora07` |
| `lovenqsp/ict__jurnal` | `farhantrader298@gmail.com` = first-name only "Farhan" |
| `swikarpat/apexict-engine` | "Swikar Patel" real name but `.local` email (`swikar@Swikars-MacBook-Pro.local`) |
| `quyennog/Breakout-VCP` | Empty repo (0 authors) |
| `S0gaN/marketmaker` | Empty repo (0 authors) |
| `JoseCprietsch/Tradeapp` | Claude bot + noreply.github.com only |
| `Sharan4405/smartMoney` | Bot email `aiorchestration.user2@nvlife.net` |
| `Hriday2006/goldpulse-trading-dashboard` | Single name "Hriday" + academic `.ac.in` email |
| `omenyofelix-sudo/Blackfelon-fx-` | Handle-only "omenyofelix" (ambiguous split) |
| `yusuke3627/fx-trading-platform` | Single name "Yusuke" |
| `raskirayhan/forex-trading-bot-setup` | Handle-only "raskirayhan" (ambiguous split) |
| `oharisigoodluck2-jpg/TradingXperienceCrypto` | Empty repo (0 authors) |
| `kailasa-ngpt/multiverse-global` | Claude bot + company static site |
| `BenjDvs/Telegram-fxBot` | "Benjamin anagha" but noreply.github.com email |
| `Saisana299/ChillFxBot` | Empty repo (0 authors) |
| `Segow18/ai-trading-robot` | `kandanelesego18` ambiguous split (Lesego = Tswana first name) |
| `derekwiper41-ctrl/mt5-trading-robot` | Empty repo (0 authors) — "derekwiper41" looked like "Derek Wiper" but no commits |

## New Bot-Email Filters (append to list)

- `aiorchestration.user2@nvlife.net` (and any `*.user*@nvlife.net` = AI-orchestration bot account)

## Name Inference Patterns (Tier 42)

- `israel.romero.apo@gmail.com` + git "Israel Romero Apo" → "Israel" "Romero Apo" (Filipino: first + maternal + paternal surname; keep both surnames in last_name)
- `alihidre29@gmail.com` + git "ali heydari" → "Ali" "Heydari" (email local-part is firstname + mis-spelled surname)
- `reihanhafidz2@gmail.com` → "Reihan" "Hafidz" (Indonesian first+last, handle "reihnxx" = short form)
- `nishanthabanda4@gmail.com` → "Nishantha" "Banda" (Sri Lankan/Sinhalese first+last)
- `yackenieball21@gmail.com` + git "Yackenie Ball" → "Yackenie" "Ball" (git name authoritative)
- `ttjokros@usc.edu` + git "Trisha Tjokrosapoetro" → "Trisha" "Tjokrosapoetro" (Indonesian; academic .edu email, FX carry research)
- `rehunter3502026@gmail.com` + git "AARAV SINGH" → "Aarav" "Singh" (git name authoritative, email local-part unrelated handle)
- `fbattig@yahoo.com` + git "Felix Battig" → "Felix" "Battig" (initial.lastname email)

## Key Findings

- **Search API still works at core=0:** The GitHub `search/repositories` endpoint has its own 10/min unauthenticated limit SEPARATE from the 60/hr core limit. The rate_limit endpoint showed `core: 0/60` yet searches continued returning full results. Don't stop searching because core is exhausted — only `git clone` (zero API) + search (separate bucket) are needed for the find→extract loop.
- **The `created:>YESTERDAY` window keeps yielding** even later in the same day — Tier 41 ran cron #2 and Tier 42 (cron #3) still found 9 fresh prospects from terms Tier 41 didn't touch.
- **Fresh productive terms this cycle:** `mql5-ea`, `gold-bot`, `forex-trading` (→ forex-algo-trading, fx-carry-alpha-audit), `fx-bot`, `trading-robot`, `ea-smc-gold` (`gold-ea`), `team-fx-bot`.
- **Dead terms this cycle:** `priceaction`, `swingtrading`, `bostrend`, `pinescript`, `orderblock`, `forex-indicator`, `forex-robot` (all 0 repos).
- **Noise terms (skip):** `supply-demand` (supply-chain/analytics, not forex), `ict-trading` (Indonesian school journals), `smart-money` (money-management apps), `daytrading` (1 stock-app), `breakout` (mostly Atari game clones).
- **`kaleemullahkhan786` farm** confirmed again across `mt5-ea`, `ea-trading`, `smart-money`, `currency-trading` — still active, filter on sight.

## Next-Cycle Term Rotation Candidates (fresh, untested)

`mt5-scalper`, `gold-scraper`, `forex-signal`, `forex-dashboard`, `xau-usd`, `gold-signal`, `currency-bot`, `forex-api`, `metatrader4`, `mql4-bot`, `ict-strategy`, `smc-indicator`, `liquidity-sweep`, `order-block`, `fair-value-gap`, `breakout-strategy`, `tradingview-pine`, `pine-script`.
