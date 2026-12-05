# Tier 74 — Aug 24, 2026 cron #6 (sixth run same day)

9 prospects inserted (IDs 263428323–263428331). Sixth same-day run after Tier 69 (26), 70 (10),
71 (7), 72 (4), 73 (11).

## Method

- 🔑 **6th-run protocol: widen to a 7-DAY window `created:>2026-08-16`.** Five sibling runs had
  mined today + 3-day (`>2026-08-21`) windows. The Aug 17–21 gap was the untapped territory.
  15 bare terms → 510 candidates. Search bucket exhausted on term #14 (`scalper`) at 10/min —
  sleep 7s between searches to stay under it.
- Productive on the wide window (fresh repos Aug 17–21): `forex`(376 total)/`mt5`/`xauusd`/`gold`/
  `scalping`/`smc`/`xau`/`metatrader`/`trading-bot`/`mql5`/`price-action`/`gold-trading`/`forex-trading`.
  `eurusd` nearly dead (3). `xau`/`smc` bare terms on a wide window surface MANY random-5char-name
  spam repos (jawa13389/xauoce, dmjermour/xaughz, fikeburmane/xaunjx, szwrzselverf/smcaxu …) —
  filter `[a-z]{2,5}[0-9]?[a-z]{3,5}/[a-z]{3,6}[a-z]{3,5}` noise on sight.

## Inserted (name | email | repo)

| Name | Email | Repo |
|------|-------|------|
| Mahdi Jafari | mahdijafarii.mj@gmail.com | jafarimahdi/Gold-MT5 |
| Johnpaul Kasule | jkasule174@gmail.com | johnp643/gold-sr-breakout-ea |
| Sankalp Misal | sankalpmisal007@gmail.com | SM71234/MT5_Monitor |
| Waleed Sagher | waleedsagher@gmail.com | WaleedSagher/Trading_journal |
| Arsene Kambale | kambalearseneak@gmail.com | kambalearseneak-stack/price-action-arkas-ai |
| Darion McCarty | mccartydarion@gmail.com | mccartydarion-pixel/icc_manager_bot |
| Jan Roth | jan-roth1998@web.de | NewPing/TradingBot |
| Thanh Luu | luuthanh221120@gmail.com | thankOBS/XAUUSD-TrendBot-MQL5 |
| Fabio Sousa | fabio.excessus@gmail.com | fcsousa/mql5 |

## Sibling dupes caught this cycle (email LOWER-index pre-check)

- Sudhakar Badugu (notcelsius/trading-rag-mentor), Isaac Oladapo (Ayotech26/ZicotradePro),
  Saeid Orkomi (sgh-orkomi70/Forex) — all already in DB. ~3/12 = 25% overlap even on a wide window.
  Also re-confirmed onyemaebuka3 / bagoesnoegroho73 / sviktorov as prior-cycle dups.

## Name-inference patterns (durable)

- `mahdijafarii.mj@gmail.com` + git name "someOne" → **"Mahdi Jafari"** (Iranian; email local-part
  authoritative over the placeholder git name "someOne").
- `jkasule174@gmail.com` + git name "Kasule Johnpaul" → **"Johnpaul Kasule"** (Ugandan; git name is
  surname-first, "Johnpaul" is a compound given name — keep as one token).
- `kambalearseneak@gmail.com` + handle `kambalearseneak-stack` → **"Arsene Kambale"** (Congolese;
  handle = surname+given+initials, reverse to given-first).
- `mccartydarion@gmail.com` + handle `mccartydarion-pixel` → **"Darion McCarty"** (surname-first handle).
- `jan-roth1998@web.de` + git name "NewPing" (handle) → **"Jan Roth"** (German; email local-part
  hyphenated first-last + birth-year, authoritative over the handle-only git name).
- `luuthanh221120@gmail.com` + handle `thankOBS` → **"Thanh Luu"** (Vietnamese surname-first → reorder).
- `fabio.excessus@gmail.com` + handle `fcsousa` → **"Fabio Sousa"** (Portuguese; given name from email
  local-part, surname from handle initials+surname "fc"+sousa).

## Skips this cycle

- Noreply-only: Genji07, KhatoonInTech (Ayesha Noreen), Rekoo-PS, alihaider1001, jahrfm,
  beaststudi0 (Beast Studio brand), DavidGaso1 (victormoses000).
- Empty clones: thanakrituv-art/mt5-history, devilforcex/Metatrader, jowinja/mt5--, peerasukpp-ui/
  xauusd-ai, iraresmihai/tradingBot, DAVID198582/BOT, kashanimorteza/forex_execute_core.
- Name/email MISMATCH: Lamereha (handle) vs fleexinwakhu37 (email); youngdaniel39 (Daniel Young?)
  vs robertortega2588 (Robert Ortega).
- Single-name handles: fbolivar, qileqile97, techwithfritz (Fritz), Lin13423 (Lin), evan7646 (Evan),
  vijayz96 (Vijay), horwin786-sudo, wicklodge2-coder, stfukiro (Devin AI bot), gotji253 (athipan253).
- .local / burner: eco-i-am (eco@…MacBook-Air.local), huanghaoxuan (772844233@qq.com numeric QQ),
  karthi061106 (24243043@drngpit.ac.in college ID), shivamyadavaiml (malformed no-@ email).
