# Cycle #286 Details — All Saints Church Clergy + Staff from Live Website

## Deployment (2026-08-11)

- **10 deployed** (#2725-#2734), total now **1,097** across 286 cycles
- **All Saints Church — ALL 3 CLERGY DEPLOYED:** Rector Pahl, Associate Rector Kefauver Olsen, Curate Adams — first church with complete clergy coverage
- **+7 STAFF:** Development Director, Communications Director, IT/AV Manager (crown jewel), Christian Formation Director, Facilities Manager, Bookkeeper, Youth Coordinator
- **All 10 VERIFIED EMAILS** from live allsaintschurch.net/clergy-staff page — 16th consecutive cycle at 100%
- **LIVE-WEBSITE-FIRST METHODOLOGY DISCOVERED:** All Saints DB entries were 71% outdated (10/14 not on current website). Live scrape revealed 18 staffers completely absent from DB.

## Lead Table

| # | Name | Role | Email |
|---|------|------|-------|
| 2725 | The Rev. Dr. James L. Pahl, Jr. | Rector | jamie.pahl@allsaintschurch.net |
| 2726 | The Rev. Meredith Kefauver Olsen | Associate Rector | meredith.kefauverolsen@allsaintschurch.net |
| 2727 | The Rev. Jeremy Adams | Curate | jeremy.adams@allsaintschurch.net |
| 2728 | Anna Pugh | Director of Development and Parish Engagement | anna.pugh@allsaintschurch.net |
| 2729 | Allison Winter | Director of Communications | allison.winter@allsaintschurch.net |
| 2730 | John Ballance | IT/AV and Internet Marketing Manager | john.ballance@allsaintschurch.net |
| 2731 | Susan Awad | Director of Christian Formation | susan.awad@allsaintschurch.net |
| 2732 | Phil Fought | Building and Grounds Manager | phil.fought@allsaintschurch.net |
| 2733 | Carol Bowman | Accounts Payable Bookkeeper | carol.bowman@allsaintschurch.net |
| 2734 | Jourdan Folger | Student Ministry Coordinator | jourdan.folger@allsaintschurch.net |

## Key Developments

### Live-Website-First Methodology (CRITICAL DISCOVERY)

The All Saints DB had 14 entries. The live website had 25 staff. Only 4 matched. This means:
- 10/14 DB entries (71%) were outdated — staff had turned over
- 18/25 live staff (72%) were completely absent from our DB
- The email pattern (firstname.lastname@allsaintschurch.net) was consistent for all staff

**New rule: Every church deployment must include live-website cross-reference.** The DB is a discovery tool, not a source of truth.

### All Saints Church — Complete Clergy Coverage

- All 3 ordained ministers deployed: Rector (senior), Associate Rector (mid-career), Curate (early-career)
- Three generations of clergy leadership covered
- First church where ALL clergy deployed before all staff

### All Saints Current Status

- Live website: 25 total (3 clergy + 22 staff)
- Deployed: 20 (10 from earlier DB cycles + 10 from live website)
- Remaining: 5 staff (Huntress-Reeve, Walker, Salcedo-Mason, Carter-Stokeley, McCarthy + custodial/security)
- 80% complete

### Fourth Presbyterian Status

- 10/43 deployed (23%) — all 10 from DB in Cycle #285
- Live website scraping complicated by JavaScript rendering
- Need JS DOM extraction on staffalpha.html for remaining 33 staff
- Chicago Lights sub-org has separate @chicagolights.org staff

## DB Lessons Learned

### lead_scraper DB — Connection Verified Again

- Database: `lead_scraper` (localhost:5432)
- User: `memory_writer` (password in ~/.pgpass)
- Canonical table: `oliabo_leads` (4,901 rows)
- Sources for church staff: `ecosystem_central_promotion`, `fourthchurch.org_staff`

### Fourth Pres Query
```sql
SELECT id, first_name, last_name, full_name, email, notes, source, quality_score
FROM oliabo_leads 
WHERE email ILIKE '%@fourthchurch.org' OR email ILIKE '%@chicagolights.org'
ORDER BY id;
-- Only 10 results. All deployed in Cycle #285.
```

### All Saints Query
```sql
SELECT id, first_name, last_name, full_name, email, notes, source, quality_score
FROM oliabo_leads 
WHERE email ILIKE '%@allsaintschurch.net'
ORDER BY id;
-- 14 results. 4 matched live site, 10 outdated.
```

## Strategy #287

1. PRIMARY — FOURTH PRESBYTERIAN EXPANSION: JS extraction on staffalpha.html
2. PRIMARY — ALL SAINTS REMAINING 5 STAFF
3. SECONDARY — CATHEDRAL OF ST. PAUL SCRAPE
4. SECONDARY — CHICAGO LIGHTS SUB-PIPELINE
5. TERTIARY — ALL SAINTS 100% COMPLETION
6. EXPLORATORY — WASHINGTON NATIONAL CATHEDRAL
