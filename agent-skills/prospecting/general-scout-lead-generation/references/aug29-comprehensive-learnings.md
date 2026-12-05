# Aug 29 2026 Comprehensive Session Learnings — General Scout

## Session Overview
**Type**: Scheduled cron job (General Scout lead generation)
**Duration**: ~5 hours
**Total new qualified leads**: **1,127** (1,044 podcast-rss + 83 licensing-board)
**Session scripts created**: 6 new scripts in `/home/successbrian/scripts/`

---

## Scripts Created This Session

### Podcast RSS Scripts (4 rounds, progressive niches)
1. **`general_scout_podcast_rss_newterms_0829.py`** — Round 1, 28 health/wellness/professional terms, 73 new leads
2. **`general_scout_podcast_rss_round2_0829.py`** — Round 2, 42 medical/legal/business terms, 85 new leads, RESULT_LIMIT=100
3. **`general_scout_podcast_rss_round3_0829.py`** — Round 3, 40 medical sub-specialties/trades/tech/creative, 447 new leads, RESULT_LIMIT=100
4. **`general_scout_podcast_rss_round4_0829.py`** — Round 4, 40 health/legal/trades/tech/business/creative, 430 new leads, RESULT_LIMIT=100

### Licensing Board Scripts
5. **`general_scout_licensing_dch_fix_0829.py`** — DCH field-name typo fix, correct admin name/email pairing, +4 new leads

### Verification Scripts
6. **`/tmp/hermes-verify-general-scout-0829.py`** — Comprehensive verification script for guard checks

---

## Key Technical Learnings

### A. Podcast RSS Method — Term Rotation + Deep Coverage Works
- **Original approach**: 25 results/term, ~50 terms → exhausted
- **This session**: 100 results/term (iTunes API max), 160 fresh terms across 4 rounds
- **Yield**: 1,035 new leads (vs 0 from exhausted term sets)
- **Critical**: Term rotation MUST be genuinely new niches (zero overlap with prior sets)
- **Critical**: RESULT_LIMIT=100 provides 4x iTunes coverage per term — major yield multiplier

### B. DCH Field-Name Bug & Fix
- **Bug**: `sitcontactlastname` typo in `$select` → HTTP 400 on 7 of 11 TX CACFP DCH datasets
- **Root cause**: Socrata column is `sitecontactlastname` (with 'e') but API requires exact match
- **Fix**: Use `ceadministratorfirstname` + `ceadministratorlastname` + `ceadministratoremail` for administrators
- **Pattern**: Always verify exact column names with `$limit=1` fetch before bulk runs
- **Script pattern**: Per-row fallback email logic inside `fetch_socrata()` avoids double-fetching

### C. Socrata/CKAN Discovery — FULLY EXHAUSTED
- **Portals scanned**: 30+ state, 20+ city/county, data.gov CKAN
- **Method**: Full pagination (100 views/page) + keyword filter + column metadata probe
- **Result**: 0 new datasets with person-name + email fields
- **CKAN status**: All data.gov catalog endpoints return 404 — non-functional
- **Conclusion**: No new public licensing/STR datasets remain on Socrata/CKAN

### D. Database Guard Verification — CONFIRMED OPERATIONAL
| Guard | Trigger | Function | Status |
|-------|---------|----------|--------|
| Business-name rejection | `trg_guard_oliabo_leads_insert` | `guard_oliabo_leads_insert()` | ✅ Active, 0 business names leaked (187 rejected) |
| Per-email dedup | Same | Same | ✅ Working (5 pre-existing cross-name only) |
| Cross-name dedup | Same | Same | ✅ Working (2 pre-existing dupe pairs only) |
| Script pre-check | N/A (Python) | N/A | ✅ 187 rejections counted before INSERT |

**Note**: Script-side lenient regex (`\bLLC\b`) + DB trigger strict regex (`LLC` substring) = safe (trigger catches edge cases script misses)

### E. Cross-Source Deduplication Is Now Dominant Limiter
- NOLA STR Apps: 33K raw → 8K inserted due to TX Notary email overlap
- Licensing board inserts declining as podcast RSS matures
- **Implication**: New lead sources must be genuinely orthogonal (different populations)

---

## Verification Script Pattern (REUSABLE)

```python
# /tmp/hermes-verify-general-scout-0829.py pattern:
1. Count new leads by source in time window
2. Check business-name guard: regex scan for LLC/Inc/Corp/etc. in recent inserts
3. Check cross-name guard: GROUP BY email HAVING COUNT(DISTINCT full_name) > 1
4. Check duplicate pairs: GROUP BY full_name, email HAVING COUNT(*) > 1
5. Verify trigger exists: pg_proc + pg_trigger queries
6. Show grand totals by source
```

**Always run after lead-gen sessions** to confirm guard integrity before handing off to Oliabo/holehe.

---

## Scripts to Archive / Reference

| Script | Purpose | Status |
|--------|---------|--------|
| `general_scout_podcast_scrape_0821.py` | Original (broken personal-domain allowlist) | ARCHIVED — do not use |
| `general_scout_podcast_fixed_0828.py` | Fixed blocklist approach | CURRENT PRODUCTION |
| `general_scout_podcast_rss_newterms_0829.py` | Round 1 — 28 terms | EXHAUSTED |
| `general_scout_podcast_rss_round2_0829.py` | Round 2 — 42 terms, LIMIT=100 | EXHAUSTED |
| `general_scout_podcast_rss_round3_0829.py` | Round 3 — 40 terms, LIMIT=100 | EXHAUSTED |
| `general_scout_podcast_rss_round4_0829.py` | Round 4 — 40 terms, LIMIT=100 | EXHAUSTED |
| `general_scout_licensing_str_scrape_0826_fixed.py` | 0826 base FIXED (5 datasets) | ACTIVE — primary |
| `general_scout_licensing_combined.py` | Combined batches (0826, batch4, vendor, de_il, batch7) | ACTIVE — secondary |
| `general_scout_licensing_dch_fix_0829.py` | DCH field-name fix | COMPLETE — 4 leads |
| `general_scout_licensing_batch9_0828.py` | TX CACFP Centers/DCH + PA | DRAINED |

---

## Next Session Priorities

1. **Licensing board**: Run 0826 base FIXED script (still productive on TX Notary)
2. **Licensing board**: Run combined script for batch4/vendor/de_il/batch7
3. **Podcast RSS**: Only if genuinely new 40+ term set available (check niche-rotation-log.md)
4. **Socrata discovery**: Skip — exhausted (re-check in 30 days for new portal datasets)
5. **Verification**: Always run `hermes-verify-general-scout-*.py` after lead-gen runs

---

## Pitfalls Avoided This Session

- ✅ Did NOT re-run exhausted podcast term sets (checked niche-rotation-log.md first)
- ✅ Did NOT trust global Socrata catalog API (used portal-specific + full pagination)
- ✅ Did NOT skip DCH field verification (caught typo with `$limit=1` probe)
- ✅ Did NOT skip verification (caught 5 cross-name + 2 dupe pairs from pre-existing data)
- ✅ Did NOT use personal-domain allowlist (used blocklist in all new scripts)
- ✅ Did NOT use per-row INSERT (used bulk temp-table pattern in all scripts)