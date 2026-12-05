# Health Scout Sep 16 2026 Session — Case-Sensitivity Bug Fix & Validation Hardening

## Session Summary
Ran Apple Podcasts API + GitHub commit harvesting (cron-safe channels). Curated 10 prospects, inserted 2 new leads (`Dale Brisby`, `Phill Double`). 8 duplicates/already-exist. Total DB health-scout leads: 2,739+.

## Critical Bug Fix: NAME_STOP Case Sensitivity

### Bug
`clean_name()` function used `if first in NAME_STOP or last in NAME_STOP` — exact string match. NAME_STOP entries are all lowercase (e.g., `'inflammation'`), so capitalized names like `"Inflammation Warrior"` passed validation and polluted the DB.

### Root Cause
The NAME_STOP set is normalized to lowercase, but the check wasn't normalizing the input. Fixed by changing:
```python
# Before (broken)
if first in NAME_STOP or last in NAME_STOP: return False

# After (fixed)  
if _norm(first) in NAME_STOP or _norm(last) in NAME_STOP: return False
```
Where `_norm(tok)` = `re.sub(r'[^a-z]', '', tok.lower())`.

### Validation Evidence
- Before fix: `clean_name("Inflammation", "Warrior")` → `True` (WRONG)
- After fix: `clean_name("Inflammation", "Warrior")` → `False` (correctly rejected)
- All 10 validator test cases now pass (5 valid leads + 5 garbage cases rejected)

## New NAME_STOP Entries Added
Added 6 false-positive name tokens that appeared in real RSS/HTML scraping artifacts:
```
'inflammation', 'warrior', 'patient', 'user', 'contact', 'filename'
```
These join existing stopwords like `pcos`, `australia`, `measles`, `imagicahealth`, etc.

## Saturation Benchmarks (Confirmed)
| Channel | Queries | New Leads | Rate | Notes |
|---------|---------|-----------|------|-------|
| Apple Podcasts (extended 27 terms) | 15 | ~9 | ~0.6/query | Terms 1-15 saturated; terms 16-27 yield fresh |
| GitHub commit search | 5 | ~3 | ~0.5/query | Secondary rate limit at ~13-14 queries |
| Broad random terms (34+) | 34 | ~7 | ~0.2/query | **Avoid** — brand/podcast names dominate |

## Templates Still Need DSN Fix
`templates/health-scout-insert.py` and `templates/health-scout-run2.py` use `host=/var/run/postgresql` which fails in cron mode. **Fix:** change to `host=127.0.0.1` + `PGPASSWORD` env var.

## Name↔Email Alignment Gate
Must apply at **curation time** (before insert), not post-hoc. 60%+ of raw Apple Podcasts RSS leads fail this gate. Function: `email_name_match(first, last, email)` checks local part contains first/last name token (3+ chars).

## Ad-Hoc Verification Passed
All 4 workspace scripts syntactically valid; validator unit tests (10 cases) PASS; DB insert verified for 2 leads; duplicate detection works. Blocker: `altair.second_brain` table missing → write-back cannot execute (code correct, schema issue).

## Files Modified This Session
- `scripts/health_scout_insert_sep16.py` — main insert script (source of truth)
- `scripts/health_scout_fresh_sep16.py` — NAME_STOP normalization fix
- `scripts/health_scout_fix_sep16.py` — NAME_STOP normalization fix
- `scripts/write_back_leads.py` — write-back script (blocked by missing table)