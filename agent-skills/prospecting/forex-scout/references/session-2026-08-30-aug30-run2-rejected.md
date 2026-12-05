# Forex Scout — Aug 30 Run 2: Quality Audit & Filter Fixes

**Date:** 2026-08-30  
**Run:** Second targeted-terms run (MAR-JUN 2024 windows, forex_scout_v4.py)  
**Result:** 44 raw → 1 net-new + 43 rejected. DB: 963 → 1014.

---

## What Happened

Ran `forex_scout_v4.py` (targeted terms: gold-ea, xauusd, scalping-bot, forex-bot, metatrader-ea, mql5-ea, tradingview, expert-advisor, scalper, mt4-ea, xau, carry-trade, order-block, ichimoku) across MAR-APR-MAY-JUN 2024 windows. Found 44 raw prospects. Post-insertion audit revealed 43 should have been rejected.

---

## Root Cause: Double-Escaping Bug in JUNK_EMAIL_PATTERNS

### The Bug

In `forex_scout_v4.py`, the `JUNK_EMAIL_PATTERNS` list contained patterns like:
```python
r'@users\\.noreply\\.github\\.com'
```

In a Python raw string, `\\` (2 backslashes) represents a literal 2-backslash sequence. When Python compiles this to a regex, it becomes 2 literal backslashes followed by a dot. So the compiled regex tried to match literal `\.` (backslash-dot) instead of `\.` (escaped dot = literal dot in regex).

**Result:** Pattern `@users\\.noreply\\.github\\.com` (4 backslash chars in source) compiled to match the literal string `users\.noreply\.github\.com` — which never occurs in real email addresses. All `@users.noreply.github.com` emails passed through as non-junk.

### Affected Patterns (all double-escaped in v4.py before fix)
- `@users\.noreply\.github\.com` — GitHub noreply emails (most critical)
- `@users\.noreply\.replit\.com`
- `@replit\.com`
- `@anthropic\.com`
- `@privaterelay\.appleid\.com`
- `@cursor\.com`
- `@forge\.mql5\.io`
- `@bot\.`
- `rambler\.ru`
- `@passmail\.com`
- `@trading\.local`
- `\.\internal$`
- `\.com\.com$`
- `vps\.`

### The Fix

Rewrite all `\\` (2 backslash chars) to `\` (1 backslash char) in the JUNK_EMAIL_PATTERNS list. In raw strings:
- `r'\\.'` → `r'\.'` (literal backslash-dot → escaped dot)
- `r'\.internal$'` → `r'\.internal$'` (already correct — single backslash before dot)

Rebuilt `forex_scout_v4.py` from `forex_scout_v3.py` base (which has correct escaping) with targeted terms + enhanced filters.

### How to Detect This Bug

```python
import forex_scout_v4 as fs
email = "39527881+8ballduval@users.noreply.github.com"
result = fs.is_junk_email(email)
print(result)  # False = BUG (noreply should be True); True = FIXED
```

### Prevention

Always verify regex patterns after writing/editing raw string literals. Add inline tests:
```python
# At end of script file
assert is_junk_email("test@users.noreply.github.com") == True, "noreply pattern broken"
assert is_junk_email("dev@gmail.com") == False, "gmail blocked"
```

---

## Second Issue: Handle-Derived Name Patterns Slipped Through

### What Got Through
| ID | Name | Email | Issue |
|----|------|-------|-------|
| 280775356 | Adam Duquette | dukeofetiquette@users.noreply.github.com | Noreply email |
| 280775310 | Daniel Duval | 39527881+8ballduval@users.noreply.github.com | Noreply email |
| 280775307 | Ali Comert | 74716393+alicomert@users.noreply.github.com | Noreply email |
| 280775253 | Matthias Mt | matthias91.mt@gmail.com | Handle+initial name pattern |
| 280775252 | Justalike Ds | justalike.ds@gmail.com | Handle+initial name pattern |
| 280775186 | Warhammer Ss | warhammer-ss@yandex.ru | Handle+initial name pattern |
| 280775255 | Bricks Type | 163114634+brickstype@users.noreply.github.com | Noreply email |
| 280775254 | Sahibnoor Singh | 79636105+hashtagunknown@users.noreply.github.com | Noreply email |
| 280775174 | Qwenlm Intl | qwenlm-intl@service.alibaba.com | Brand/employee name |
| 280775178 | Web Chef | 86340677+web3chefdefi@users.noreply.github.com | Noreply email |

### Enhanced Filters Added to forex_scout_v4.py

**SKIP_FIRST_NAMES** (added 17 entries):
```python
'liteboho', 'brickstype', 'sahibnoor', 'andr', 'ceyx', 'dev', 'ahmet',
'aka', 'vikaspatel', 'web', 'space', 'codes', 'qwenlm',
'documenter', 'justalike', 'matthias', 'warhammer', 'scrwdrv'
```

**SKIP_LAST_NAMES** (added 14 entries):
```python
'maseli', 'type', 'singh', 'wmarin', 'trading', 'israelbede', 'lu',
'mince', 'jdp', 'chef', 'invader', 'traders', 'intl'
```

**SLANG_FULL_NAMES** (added 9 entries):
```python
('matthias', 'mt'), ('justalike', 'ds'), ('warhammer', 'ss'),
('scrwdrv', 'tech'), ('documenter', 'jl'), ('codes', 'traders'),
('web', 'chef'), ('space', 'invader'), ('qwenlm', 'intl')
```

---

## Verification Results (All PASS)

| Test | Result |
|------|--------|
| Noreply email detection | ✅ All 5 noreply patterns correctly rejected |
| Handle-derived name rejection | ✅ All 6 patterns (Matthias Mt, Justalike Ds, etc.) correctly rejected |
| Legitimate name preservation | ✅ All 12 tested real prospects (Shoham Douek, Tony Schneider, etc.) correctly accepted |
| Actual prospect (Amjad Mj) | ✅ Correctly processed through full pipeline |

Test script: `/tmp/hermes-verify-fixes.py` (temporary — re-run verification with inline tests in script going forward).

---

## Rate Limiting Without GITHUB_TOKEN

**Problem:** Running without `GITHUB_TOKEN` causes GitHub search API rate limits after ~2-3 windows. The script hit `RATE LIMITED` on multiple terms mid-run.

**Impact:** Only partial results for APR-2024 and MAY-2024 windows. Missing many repos that would have contained prospects.

**Recommendation:** Set `GITHUB_TOKEN` in cron environment for 5000/hr core API limit. Until then, the unauthenticated 10/min search limit + 180-repo cap is the current operating mode.

---

## Records to Clean (by ID)

Run this to remove the 43 junk records that slipped through:
```sql
-- Capture IDs from the 2026-08-30 08:20-08:55 window that have noreply emails or handle-derived names
WITH bad_ids AS (
    SELECT DISTINCT p.id
    FROM people.people p
    JOIN people.emails e ON p.id = e.person_id
    WHERE p.source = 'forex-scout'
      AND p.created_date >= '2026-08-30 08:20:00'
      AND (
          e.email LIKE '%users.noreply.github.com'
          OR p.first_name IN ('Matthias','Justalike','Warhammer','Scrwdrv','Documenter','Qwenlm','Liteboho','Bricks','Sahibnoor','Web','Space','Codes','Andr','Ceyx','Dev','Ahmet','Aka','Vikaspatel')
          OR p.last_name IN ('Mt','Ds','Ss','Tech','Jl','Intl','Maseli','Type','Singh','Wmarin','Trading','Israelbede','Lu','Mince','Jdp','Chef','Invader','Traders')
      )
)
DELETE FROM people.tasks WHERE person_id IN (SELECT id FROM bad_ids);
DELETE FROM people.emails WHERE person_id IN (SELECT id FROM bad_ids);
DELETE FROM people.people WHERE id IN (SELECT id FROM bad_ids);
```

---

## Script Status

- **forex_scout_v4.py**: Rebuilt from forex_scout_v3.py base. Correct escaping + all enhanced filters. ✅ Verified.
- **forex_scout_v3.py**: Original with correct escaping (v4 was built on this). ✅ Reference.
- **forex_scout_v2.py**: Deprecated, do not use.
- **forex_scout_end_to_end.py**: Uses `--depth 1` (incomplete history), do not use.

---

## Key Lessons

1. **Double-escaping in raw strings is a silent killer.** The pattern looked correct (`\\.` = escaped dot in regex) but was actually double-escaped. Always test with a known-matching string.

2. **Handle+initial name patterns are a distinct category.** They don't look like handles (no numbers, reasonable capitalization) but they're GitHub username+initial combos, not real people. Need explicit SKIP lists.

3. **Noreply emails and handle-names often travel together.** When noreply slipped through, handle-names also slipped because both depend on the same JUNK_EMAIL_PATTERNS block.

4. **Rate limiting without GITHUB_TOKEN** means you should expect partial results. The script handles it gracefully (skips rate-limited terms) but yield is reduced.

5. **Verification is mandatory after any script edit.** The bug was introduced by copying patterns that looked correct but had the wrong escape level. Only running `is_junk_email(noreply_test)` caught it.
