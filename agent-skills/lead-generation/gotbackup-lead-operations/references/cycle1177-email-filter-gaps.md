# Cycle #1177 Email Filter Gaps — Technical Detail

Found during Cycle #1177 post-fix analysis (Sep 16 2026). Two email validation gaps allowed bad leads through while good leads were correctly filtered.

## Gap 1: `gmx.net` Missing from FREE_EMAIL_RE

The Python free email regex (`FREE_EMAIL_RE` in cycle1177_find_apply.py lines 64-87) includes `@gmx.com` but NOT `@gmx.net`. GMX is a free email provider — `gmx.net` should be added alongside `gmx.com`.

**Impact**: `ralf.herold@gmx.net` passed as a verified lead in cycle 1177 (health-scout source).

**Fix**: Add `gmx.net` (and likely `gmx.de`, `gmx.eu`) to FREE_EMAIL_RE:
```python
r'@(gmail|yahoo|hotmail|aol|outlook|live|msn|icloud|me|mac|protonmail|inbox|gmx)\.com$|'
r'@gmx\.(com|net|de|eu)$|'  # ADD THIS LINE
```

## Gap 2: `.org` School Districts Bypass Government Domain Regex

The `is_bad_email()` government subdomain regex (lines 258-259):
```python
if re.search(r'@.*(co|ci|lib|k12|isd)\.[a-z]{2}\.us$', email, re.I):
    return True
```

This matches patterns like `@anything.k12.tx.us` but NOT `@katyisd.org` because `.org` is not `.us`. School districts with `.org` domains pass through unchecked.

**Impact**: `janetsanchez@katyisd.org` and `pvargas@stpiusxschoolcc.org` both passed as verified leads (npi_atlanta source).

**Fix Options**:
1. Extend regex to also check `.org` for k12/isd prefixes: `r'@.*(k12|isd)\.[a-z]+\.(org|edu|com)$'`
2. Add known school district domains to JUNK_DOMAINS reactively (current pattern)
3. Add a general `.org` education domain check: `r'@.*(school|sd|usd|college|university|edu)\.org$'`

## Impact Assessment

**2 of 10 passed leads (20%) in Cycle #1177 had email issues**:
- `janetsanchez@katyisd.org` — school district (.org)
- `ralf.herold@gmx.net` — free email provider (gmx.net gap)

Both should have been rejected by `is_bad_email()` but slipped through due to gaps in the validation logic.

## Related
- See `cycle1177-analysis.md` in memory for full cycle analysis
- See `cycle1177-success-summary.md` for the successful run results
- See `references/source-quality-analysis-1177.md` for source-level audit