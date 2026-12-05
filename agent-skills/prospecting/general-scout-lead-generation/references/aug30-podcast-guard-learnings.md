# Aug 30 2026 Podcast RSS Guard Learnings

## Summary
Strengthened the business-name poison guard for podcast RSS lead generation to catch organization names that don't contain legal suffixes (LLC, INC, etc.). Verified 0 organization-name leaks in the session results.

## Key Changes
1. **Extended BUSINESS_NAME_RE pattern** in `/home/successbrian/scripts/general_scout_podcast_scrape_0821.py`:
   - Added organization-specific keywords: `CHURCH|MINISTRY|EDUCATION|FOUNDATION|UNIVERSITY|COLLEGE|SCHOOL|INSTITUTE|SEMINARY|STOREFRONTS?`
   - Also added missing `SOLUTIONS` keyword (was absent from initial guard)
   - Final pattern: `(LLC|INC|CORP|CORPORATION|LTD|LLP|COMPANY|P\.?C\.?|PLLC|PARTNERSHIP|GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|SERVICES|SOLUTIONS|CONSULTING|CONSTRUCTION|PROPERTIES|REALTY|MANAGEMENT|AGENCY|VENTURES|CHURCH|MINISTRY|EDUCATION|FOUNDATION|UNIVERSITY|COLLEGE|SCHOOL|INSTITUTE|SEMINARY|STOREFRONTS?)\b|&`

2. **Updated DB trigger** `lead_scraper.guard_oliabo_leads_insert()` to match the strengthened pattern exactly.

3. **Rotated to fresh TERMS** in the script:
   - Trades & Contractors: plumbing, hvac, roofing contractor, electrical contractor
   - Health & Medical: medical doctor, dental practice, physical therapy
   - Financial & Insurance: financial advisor, insurance agent, mortgage broker
   - Legal & Professional: small business attorney, cpa accountant
   - Local Services: church pastor, auto repair, landscaping
   - Additional fresh terms: business, sales, marketing, investing, nutrition podcasts

## Session Results (Aug 30 2026)
- Podcasts checked: 419 (20 terms × ~21 results each)
- Feeds with email found: 55
- Unique personal emails: 43
- Business-name rows rejected: 9 (strengthened guard working correctly)
- New qualified leads INSERTED: 9
- All emails: gmail.com or yahoo.com (personal domains)
- Zero organization-name leaks: ✓

## Verification Process
1. Verified script-level `_is_business_name()` function correctly rejects organization names and accepts person names
2. Verified DB trigger correctly blocks organization names and allows person names
3. Confirmed zero org-name leaks in inserted leads
4. Manual removal of one borderline case ("Art Storefronts" - company name not caught by keyword guard)

## Critical Learnings
- **Guard synchronization is essential**: Script and DB trigger guards MUST be identical. When updating one, update the other immediately.
- **Keyword guard limitations**: Some organization names may not be caught by keyword patterns alone (e.g., "Art Storefronts" - likely Art Storefronts, Inc.). Consider supplementary validation for high-risk sectors.
- **Term rotation restores yield**: Fresh TERMS (especially trades, health, finance, legal, local services) produced qualified leads even after previous term sets were exhausted.
- **Verification is non-negotiable**: Always run ad-hoc verification tests after guard changes before trusting production runs.

## References
- See the updated `general-scout-podcast-scrape_0821.py` script for the strengthened `_is_business_name()` function
- See the DB trigger `lead_scraper.guard_oliabo_leads_insert()` for the synchronized guard
- See `scripts/verify_business_name_guard.py` in `/tmp` for verification pattern (created during session)