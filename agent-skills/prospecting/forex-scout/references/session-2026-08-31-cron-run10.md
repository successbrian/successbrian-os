# Forex Scout — Aug 31 Run 10 (DEC-2021 + NOV-2021 windows)

## Result
- 23 raw inserted → 3 deleted + 2 name-fixed → **20 net-new**
- 84 repos after pre-filter (sorted by stars desc)
- DB total: 1,565 → 1,585 forex-scout people
- 14 targeted terms, unauth (no GITHUB_TOKEN)

## Rate limiting (unauth search API = 10/min) — DEC-2021 UNDER-MINED
8 of 28 search calls hit `RATE LIMITED` and returned 0 repos:
- DEC-2021: `gold-ea`, `mt4-ea`, `xau`, `carry-trade`, `order-block`, `ichimoku` (6 terms)
- NOV-2021: `gold-ea`, `tradingview` (2 terms)

The 7s sleep yields ~8.6 searches/min, which *should* stay under 10/min, but GitHub's
secondary (abuse-detection) rate limit fires on unauthenticated bursts regardless.
**Consequence:** DEC-2021 is partially mined. The next run should RE-RUN DEC-2021 +
NOV-2021 (email dedup is idempotent — safe) to catch the rate-limited terms BEFORE
advancing to OCT-2021 + SEP-2021.

## Cleanup this run (3 deleted)
- `Desktop Kalvin` (kjohnston44@qub.ac.uk) — git author `DESKTOP-KALVIN\Kalvin`, the
  Windows machine name became first_name. Root cause fixed in `infer_name()`.
- `Domo Arigato` (domo.arigato@live.com) — Japanese "thank you very much", slang
  placeholder handle, not a real name.
- `Kishan Kp` (kishan.sutex.kp@gmail.com) — "Kp" initials-as-surname fragment (Sutex
  Bank employee; `sutex` is a company, `kp` is not a surname).

## Names fixed (2, accent mangling)
- `Fr Vergez` → `Frederic Vergez` (git author "Frédéric Vergez"; `re.findall([A-Za-z]+)`
  splits on the non-ASCII `é`, dropping it → first="Fr")
- `Guilherme Trist` → `Guilherme Tristao` (git author "Guilherme Tristão"; `ã` dropped)

## New filters / fixes added to v4.py
- `infer_name()`: split `author_name` on `\` and use the RIGHT side (Windows
  `DOMAIN\user` → `user`) — this is the Run 5 pitfall finally coded in.
- SKIP_FIRST_NAMES += `desktop, domo`
- SKIP_LAST_NAMES += `kp`

## Next windows
**Re-run DEC-2021 + NOV-2021 first** (rate-limit gap), then advance WINDOWS to
OCT-2021 + SEP-2021.
