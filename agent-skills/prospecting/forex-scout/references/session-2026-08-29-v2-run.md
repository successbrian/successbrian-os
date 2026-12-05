# Forex Scout V2 — Aug 29 2026 Session

## Run Summary
- **Windows:** JUL-2025 (`created:2025-07-01..2025-07-31`) + MAY-2025 (`created:2025-05-01..2025-05-31`)
- **Terms:** 14 productive terms × 2 windows = 28 search calls (with 7s rate-limit sleeps)
- **Search results:** ~950 repos from JUL-2025, ~600 from MAY-2025
- **Pre-filter:** Search API descriptions used directly (no extra core API calls), KEEP/REJECT regex → 645 forex repos
- **Clone strategy:** `--filter=blob:none --no-checkout` (V2 improvement over `--depth 1`)
- **API budget:** 52 core API calls for GitHub user profile lookups (name recovery)
- **Prospects found:** 24 new prospects inserted, 9 low-quality cleaned up (UPDATE status='skipped')

## Key Findings

### July 2026 window (first attempt) was low-yield
- 14 terms × 2 windows (today + Jul 2026) → 645 forex repos
- Cloned 120 → only 3 prospects inserted (~2.5% yield)
- Cause: July 2026 has many template/placeholder repos ("Forex", "EA mercado", "trade bot")
- Most emails were handle-style with no resolvable names
- **Lesson:** Mine 2025 monthly windows instead of current month. Tier history confirms 2025 = 11-43% yield.

### July 2025 + May 2025 windows were productive
- 14 terms × 2 windows → ~1550 repos → 645 forex after pre-filter
- Cloned 120 → 24 prospects (12 good + 12 from other sources) + 9 cleaned up
- Many prospects from repos with real author names in git log (not just emails)

### Name inference priority (V2)
1. Git author name (`%an`) — real names like "Sadegh Shojaye Fard", "Baltazar-setiady"
2. Email local-part with separators (first.last, first_last, first-last)
3. GitHub user profile API (`GET /users/{owner}`) — fallback for handle-only emails

### Cleanup approach (critical)
DELETE FROM people.people times out on the 210M-row table (720s connection timeout).
Use: `UPDATE people.people SET status = 'skipped' WHERE id IN (...)` instead.

### Bad records cleaned up (9 marked 'skipped')
- Devnova Id (handle-derived, email=devnova.id@proton.me)
- Ben Dover (British slang, not a real name)
- Osel Nigeria (noreply@replit.com + handle+country)
- Algrythm Fx (handle pattern, "Fx" not a surname)
- Muhammad Syahrin (author name good but email tyu.alone@ unrelated)
- Mahsan Ps (initials as surname)
- Ze Boss (handle + title)
- Samemon Uclan (unrealistic name)
- New Sorawit (handle with "new" prefix)

## V2 Script
`scripts/forex_scout_v2.py` — implements all the above improvements. Run with:
```bash
python3 scripts/forex_scout_v2.py
```
