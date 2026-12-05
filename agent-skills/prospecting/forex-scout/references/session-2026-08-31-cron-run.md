# Forex Scout — Aug 31 Cron Run

**Result: 20 net-new prospects (IDs 281432794–281432945)**

## Source Status
| Source | Status |
|--------|--------|
| Reddit r/Forex | 403 BLOCKED (Cloudflare) |
| Twitter/X | 403 BLOCKED (login wall) |
| YouTube | BROKEN (HTML changed Aug 28) |
| GitHub targeted-terms | 20 net-new ✅ |

## Windows: AUG-2023 + JUL-2023
- 14 targeted terms (gold-ea, xauusd, scalping-bot, tradingview, expert-advisor, scalper, mql5-ea, order-block, ichimoku, xau, carry-trade, mt4-ea, metatrader-ea, forex-bot)
- 202 forex repos found → 180 processed (sorted by stars desc)
- 20 net-new written to DB

## Quality Findings

### Junk records that slipped through (must clean)
- **ID 281432897 "Im Business"** — handle `im.kuro.business@gmail.com` → email local-part split by dots gives first="Business" (a company name, not a person). Fix: add `business` to `SKIP_FIRST_NAMES`. This was caught post-run and the SKILL.md has been updated.

### Valid personal email domains confirmed
- `@microsoft.com`, `@hotmail.com`, `@outlook.com`, `@live.com` — these are **VALID** personal email domains. Microsoft employees use personal corporate emails on GitHub commits. Do NOT add to JUNK_EMAIL_PATTERNS. Filter by name/email mismatch instead.
- `@naver.com` (Korean) — valid personal
- `@fpts.com.vn` (Vietnam) — valid personal
- `@yahoo.com` — valid personal

## New Filters Added
1. `business` added to `SKIP_FIRST_NAMES` in SKILL.md (Aug 31)
2. SKILL.md updated: `@microsoft.com`/`@hotmail.com` explicitly NOT added to JUNK_EMAIL_PATTERNS (Aug 31)

## Next Windows
Advance WINDOWS in `forex_scout_v4.py` to:
```python
WINDOWS = [
    ("2023-06-01..2023-06-30", "JUN-2023"),
    ("2023-05-01..2023-05-31", "MAY-2023"),
]
```

## Run Script
`python3 forex_scout_v4.py` — targeted-terms approach, runs in background with `notify_on_complete=true` and `background=true`.
