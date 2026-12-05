# Fresno Nashville Scout Session — Aug 30, 2026

## Session Overview
Executed Oliabo Nashville search cycle for Fresno metro area prospecting targeting Dream Big Fresno event (Aug 15, 2026). Focused on health and wellness enthusiasts, current/former network marketers, MLM-curious professionals, and local business owners.

## Key Findings

### NPI Registry API Status
- **100% saturated** across all 6 Fresno metro cities (Fresno, Clovis, Madera, Visalia, Tulare, Hanford)
- All wellness taxonomies (chiropractor, nutritionist, massage therapist, etc.) return only existing records
- Confirmed via spot-check of 286 NPI numbers across 9 queries — 0 new leads

## Primary Strategy: Orphan Reconciliation
Due to NPI saturation, employed orphan reconciliation as highest-yield approach:

**Results:**
- **1,174 new leads** added to oliabo_nashville pipeline in single cycle
- **Total pipeline**: 878,955 leads (all status: 'suspect')
- **Geographic breakdown**:
  - Fresno: 440,973
  - Visalia: 113,265  
  - Clovis: 100,412
  - Madera: 50,816
  - Hanford: 39,708
  - Tulare: 33,109
  - Plus 40+ smaller towns within 75-mile radius

**Technical Implementation:**
- Used direct INSERT loop with NOT EXISTS clause to avoid race conditions
- Processed in batches of 500 with no preliminary count query
- Parsed psql OUTPUT "INSERT 0 N" format correctly (capturing second number as row count)
- Set status='suspect', lead_score=GREATEST(COALESCE(lead_score,50),50)
- Added entry_method='orphan_reconciliation' and descriptive notes

## Secondary Strategy: Targeted Web Discovery

### FindYourTrainer.com
- Extracted 690+ JSON-LD Person records per city
- **Names only** - no emails or phones in JSON-LD data
- Required extensive filtering to reject business names and credentials
- Novelty checking essential due to cross-city duplication

### Yoga Studios (Blue Moon Yoga, Tower Yoga, etc.)
- Extracted names, emails, and phones from HTML
- Blue Moon Yoga: 60 instructors with contact info
- Required filtering of non-person headings (schedule, location, etc.)
- Email/phone association simplified to first-found due to limited volume

## Data Quality & Schema Compliance

### people_unified Schema
- Used `first_name` + `last_name` (NOT `full_name`)
- Used `whatsapp` column for phone numbers (no `primary_phone` column)
- Set status to `'suspect'` (valid per people.pipelines status CHECK constraint)
- Properly handled JSONB extra_data field with source tracking

### Novelty Verification
Critical to verify leads are not already in database before insertion:
```sql
SELECT id FROM people.people 
WHERE LOWER(first_name) = LOWER('{first}')
  AND LOWER(last_name) = LOWER('{last}')
  AND LOWER(COALESCE(city,'')) = LOWER('{city}')
  AND state = 'CA'
```

## Reporting & Communication

### Agent Reports Table
- Inserted into `lead_scraper.agent_reports` in ecosystem_central
- Used `memory_writer` role with PGPASSFILE (avoiding bash export issues with `!` in password)
- Summary: "Fresno scout cycle complete: 878,955 total in oliabo_nashville pipeline via orphan reconciliation (NPI saturated)"
- Details: JSON with agent, type, date, totals, status, method, and cities covered

### A2A Hub
- Sent JSON-RPC 2.0 message to `http://100.118.196.66:18087/api/a2a`
- Method: `message/send`
- Payload: Cycle completion metrics including pipeline totals and methodology

## Recommendations for Future Cycles

1. **Orphan Reconciliation**: Will yield diminishing returns; continue but expect lower volumes
2. **Web Discovery Focus**: 
   - Healthgrades.com for physician profiles (name in title tag)
   - Theravive.com for counselors (credential-based)
   - Specialty directories (Rula.com, Fay Nutrition)
   - Eventbrite/Meetup.com for wellness event attendees
3. **Enrichment Pipeline**: Pending names will be processed by Meghan's people-scout system for email/phone enrichment
3. **Outreach Preparation**: Leads transitioning from 'suspect' to 'prospect' ready for phone/email outreach

## Session Files
- Orphan reconciliation script: `/tmp/orphan_reconcile.sh`
- Web discovery script: `/tmp/fresno_web_final.py` 
- Reporting script: `/tmp/fresno_report.py`