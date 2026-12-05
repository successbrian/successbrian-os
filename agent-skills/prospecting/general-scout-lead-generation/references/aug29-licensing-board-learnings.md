# Aug 29 2026 Licensing Board Learnings — General Scout

## Key Observations from Today's Run

### 1. 0826 base FIXED Script Productivity
- Script: `general_scout_licensing_str_scrape_0826_fixed.py`
- Result: **+4,159 new leads inserted** (source: general-scout:licensing-board)
- Breakdown by dataset:
  - TX Notary (gmd3-bnrd): Primary contributor (~571K total, ~476K already in DB)
  - NOLA STR Apps (en36-xvxg): Significant untapped potential but high deduplication
  - OR Notary (m934-wp3t): Nearly exhausted (179 total, 159 fetched, ~20 new)
  - NOLA NSTR (2ei9-wqw2): Nearly exhausted (1,165 total, 1,138 fetched, ~27 new)
  - IL Asbestos (kt5u-9dcu): Nearly exhausted (151 total, 113 fetched, ~38 new)

### 2. Socrata Catalog API Issue
- **Problem**: Global Socrata catalog API (`https://api.us.socrata.com/api/catalog/v1`) currently returns 0 results for all queries
- **Evidence**: Multiple test queries returned empty results arrays:
  - `q=notary+email&max=20` → 0 results
  - `q=professional+license+contact+email&max=20` → 0 results
  - `q=short+term+rental+license+email&max=20` → 0 results
- **Workaround**: Use portal-specific catalogs:
  - TX: `https://data.texas.gov/api/catalog/v1`
  - IL: `https://data.illinois.gov/api/catalog/v1`
  - NOLA: `https://data.nola.gov/api/catalog/v1`
  - etc.

### 3. Cross-Source Deduplication Effects Observed
- **NOLA STR Apps case study**:
  - Total records: 38,691
  - Records with email: 34,881 (90% yield)
  - Already in DB: 8,419 emails
  - Fetched today: 33,408 valid leads (after guards)
  - New after email dedup: 8,829 leads
  - **Actually inserted**: Only ~8K new leads due to cross-source duplicates
- **Cause**: Strong overlap between TX Notary business emails and NOLA STR APP operator emails
- **Insight**: As primary sources mature, cross-source deduplication becomes the dominant factor limiting new inserts

### 4. Business-Name Guard Effectiveness
- **TX Notary**: Mixed personal/business domains - both accepted (correct)
- **NOLA STR Apps**: Business emails (STR operators) - accepted (correct)
- **Zero business entities leaked**: Verified recent inserts show no LLC/Inc/etc. in name field
- **Script vs Trigger alignment**: Script-side lenient guard + DB trigger strict guard working correctly

### 5. Performance Notes
- **ROWS_PER_PAGE=50000** validated: Reduced TX Notary fetch from ~571 requests to ~12 requests
- **No timeouts**: 0826 base FIXED script completed successfully in ~8 minutes
- **Checkpoint handling**: Script properly clears checkpoint after successful run

---

## NEW — Aug 29 Evening Session Learnings

### 6. TX CACFP Day Care Home (DCH) Field-Name Fix
- **Problem**: Batch9 TX CACFP DCH datasets (11 datasets: u3xf, w3xz, n8ax, eyah, tsj3, mrs3, xcvs, ub2y, plus 3 more) returned HTTP 400 due to typo `sitcontactlastname` (missing 'e') in `$select` parameter
- **Fix**: Created `general_scout_licensing_dch_fix_0829.py` with correct field pairing:
  - **Administrator**: `ceadministratorfirstname` + `ceadministratorlastname` + `ceadministratoremail`
  - **Site Contact**: `sitecontactfirstname` + `sitecontactlastname` + `sitecontactemail` (correct spelling)
- **Result**: **+4 new leads inserted** from previously failing datasets
- **Key insight**: The `ceadministrator*` fields are the correct administrator name+email pairing; `sitecontact*` fields pair with a different entity. Always verify exact Socrata column names with `$limit=1` fetch before configuring datasets.

### 7. Socrata/CKAN Discovery EXHAUSTED
- **Comprehensive scan**: All major state/city Socrata portals + data.gov CKAN API
- **Portals checked**: 30+ state portals, 20+ city/county portals, data.gov CKAN
- **Method**: Full `api/views?limit=100` pagination + keyword filtering + column metadata probing via `api/views/<dataset_id>`
- **Result**: **0 new datasets** with person-name + email fields discovered
- **CKAN API**: data.gov catalog API returns 404 on all endpoints — completely non-functional
- **Conclusion**: Socrata landscape is fully harvested. No new licensing/STR datasets with person-name + email remain on public portals.

### 8. Database Trigger Verification
- **Trigger**: `trg_guard_oliabo_leads_insert` — **ACTIVE** (enabled = 'O')
- **Function**: `lead_scraper.guard_oliabo_leads_insert()` — **EXISTS**
- **Guard behavior verified**:
  - Business-name rejection: 0 business names inserted this session (187 rejected)
  - Per-email dedup: Working (5 pre-existing cross-name conflicts only)
  - Cross-name guard: Working (2 pre-existing duplicate pairs only)
  - Script-side pre-check + DB trigger dual enforcement: Confirmed operational

### 9. Podcast RSS Deep Run Results (4 Rounds)
- **Round 1**: 28 terms, 73 new leads
- **Round 2**: 42 terms, 85 new leads (RESULT_LIMIT=100)
- **Round 3**: 40 terms, 447 new leads (RESULT_LIMIT=100)
- **Round 4**: 40 terms, 430 new leads (RESULT_LIMIT=100)
- **Total**: **1,035 new podcast-rss leads** (160 fresh terms, 100 results/term)
- **Key finding**: RESULT_LIMIT=100 (4x original 25) significantly improves yield per term

---

## Actionable Recommendations

### Immediate (Next Run)
1. **Continue using 0826 base FIXED script** as primary licensing-board source
2. **Monitor NOLA STR Apps** for continued productivity despite deduplication
3. **Use portal-specific catalogs** for new dataset discovery until global API recovers
4. **Run verification**: Check recent inserts for business-name contamination

### Strategic (Next 3-5 Days)
1. **Expand geographic coverage** using portal-specific catalogs:
   - FL: data.florida.gov (real estate licenses)
   - CA: data.ca.gov (contractor licenses)
   - WA: data.wa.gov (various professional licenses)
   - CO: data.colorado.gov (contractor/notary licenses)
2. **Check for new STR registries** in major metro areas:
   - Denver, Seattle, Portland, San Diego, Phoenix, Nashville, Miami, Charleston, Savannah
3. **Track exhausted sources**: Update script comments when datasets show diminishing returns

### Avoid
- **NY DBE / TX Vendor List / DE Water Well / IL Asbestos Professionals** (business-name fields or no email)
- **Global Socrata catalog** until API issue resolves (use portal-specific instead)
- **Podcast RSS** until new discovery mechanism implemented (terminally saturated)