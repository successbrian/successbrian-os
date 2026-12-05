# Forex Scout — Aug 30, 2026 Cron Run 6

**Result:** 34 net-new prospects inserted (IDs 2,810,10,173–2,810,10,320).
DB count: 1,164 → 1,197. **2 low-quality records deleted** (bracketed email,
corporate tradingview.com) → **32 clean prospects** remain from this run.

## Run configuration

- **Script:** `forex_scout_v4.py` (WINDOWS patched to OCT-2023/SEP-2023)
- **Windows:** OCT-2023, SEP-2023
- **Terms:** 14 targeted: gold-ea, xauusd, scalping-bot, forex-bot, mql5-ea,
  tradingview, expert-advisor, scalper, mt4-ea, xau, carry-trade, order-block, ichimoku
- **GITHUB_TOKEN:** not set (60 core req/hr unauthenticated)
- **Repos processed:** 165 after description pre-filter

## Window yields

| Window  | Top terms by repo count | Net-new prospects |
|---------|-------------------------|--------------------|
| OCT-2023 | tradingview (65), forex-bot (9), scalper (9) | ~20 |
| SEP-2023 | tradingview (48), xau (10), order-block (8)   | ~14 |

Both windows productive. Advance to AUG-2023 + JUL-2023 next cycle.

## Quality issues + fixes applied to forex_scout_v4.py

| Issue | Example | Fix |
|-------|---------|-----|
| `dev@` pattern false-positive | `dev@gmail.com` rejected | Removed `r'dev@'` — gmail.com is valid |
| Corporate employee emails | `ochernenko@tradingview.com` | Added `@tradingview\.com`, `@binance\.com`, `@alibaba\.com`, `@juliadocs\.github\.io` |
| Malformed bracketed emails | `[tarequeahmed46@gmail.com]` | Added `r'\['` bracket-detection pattern |
| Handle-derived surnames | `Todsapol Nd` (Nd from `todsapol.nd@`) | Added `nd` to SKIP_LAST_NAMES |
| Patch-tool backslash doubling | `r'\\.home$'` = invalid regex | Use Python `chr(92)` byte-level patching, NOT `patch` tool, for patterns with backslashes |
| Duplicate people (name inversions) | `Manuel Heck` vs `Heck Manu` from same repo | Known gap — need fuzzy name dedup |
| Handle-as-name | `Gtsilver Work` from `gtsilver.work@` | Known gap — need real-name structure heuristic |

## Verification (25 tests, all PASS)

All 60 JUNK regex patterns compile (no unterminated character sets).
dev@gmail.com correctly NOT junk. Corporate/bracketed/home domains correctly junk.
Skip lists correctly reject handle-derived surnames.

## Key technique validated

`git clone --filter=blob:none --no-checkout` + `git log --all --format='%an|%ae'`
captures ALL contributor emails across full commit history (not just latest
commit as `--depth 1` would). Critical for multi-author repos.

## WINDOWS

Advanced to OCT-2023 + SEP-2023 (JAN-2024/DEC-2023 mined by run5).
