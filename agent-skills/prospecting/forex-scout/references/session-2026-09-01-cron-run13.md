# Sep 1 Run 13: OCT-2021 + SEP-2021 Re-Run

**0 net-new prospects** — Run 12 already captured all productive term×window combos.

138 repos processed (vs 126 in Run 12 — rate-limited searches re-surfaced some repos
previously hidden, but all clean emails were already in DB).

**Rate-limited searches confirmed resolved:**
- OCT-2021: `gold-ea` (was rate-limited Run 10/12), `xauusd` (was Run 10/12), `mt4-ea` (was Run 10/12)
- SEP-2021: `scalper` (was rate-limited Run 10)

All returned real repos and were fully processed in Run 12. Zero net-new on re-run
confirms binary exhaustion of OCT-2021 + SEP-2021 windows.

**Window advancement:** WINDOWS advanced to AUG-2021 + JUL-2021.
Verified via ad-hoc script (py_compile + 8 tests: all PASS).

**2021 windows yield trend:**
- DEC-2021 + NOV-2021: 15 net-new (Run 11)
- OCT-2021 + SEP-2021: 31 net-new (Run 12), 0 on re-run (Run 13)
- Next: AUG-2021 + JUL-2021 (set in forex_scout_v4.py)

**Warning:** If AUG/JUL-2021 yield <10 net-new, the entire 2021 GitHub window supply
is exhausted. Next strategic step: evaluate new sources (HN Show HN via GitHub commits?
MQL5.com developer profiles? Mastodon fediverse forex communities?). Surface to
Meghan in next huddle.
