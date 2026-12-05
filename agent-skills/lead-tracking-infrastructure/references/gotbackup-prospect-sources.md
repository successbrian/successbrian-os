# Got Backup Prospect Sources — people_unified Database

**Discovered:** 2026-08-30 (Heartbeat #841+)
**Database:** people_unified
**Schema:** lead_scraper (primary), public (secondary)

---

## Primary Source: `lead_scraper.oliabo_leads` (324,529 records)

| Source | Count | Professions | Contact Quality | Notes |
|--------|-------|-------------|-----------------|-------|
| `npi_drjerryzoom` | 322,359 | **Nurses/NPs** (RN, NP, LPN, CRNA), Occupational Therapists, Massage Therapists, Social Workers, Lactation Consultants, Speech-Language Assistants | Phone only (mostly) | NPI registry data via Dr Jerry Zoom search. Best for healthcare. |
| `fastexpert_realtor` | 739 | **Real Estate Agents** | Email + Phone | Nashville/TN area focus. High quality contacts. |
| `church_staff_directory` | 222 | **Pastors/Ministry Staff** | Email only | Multi-state (GA, IL, etc.). Church staff emails. |
| `church staff pastor email\|geo:mn_statewide` | 37 | **Pastors/Ministry** | Email only | MN churches specifically. |
| `church staff email\|geo:mn_statewide` | 37 | Church staff | Email only | General church staff. |
| `wellness center email\|geo:mn_statewide` | 30 | **Wellness/Small Biz** (chiropractic, yoga, massage, nutrition) | Email only | Edina/MN wellness centers. Business emails. |
| `nonprofit organization contact email\|geo:mn_statewide` | 7 | **Nonprofit/Small Biz** | Email only | Council of churches, charities, housing nonprofits. |
| `health food store email\|geo:mn_statewide` | 6 | **Small Biz** | Email only | Co-ops, Whole Foods, Trader Joe's. |
| `lacrossechamber.com/staff` | 6 | **Chamber/Small Biz** | Email only | La Crosse WI chamber staff. |
| `school district contact email\|geo:mn_statewide` | 1 | **Teachers** | Email only | Edina Schools Communications. |
| `oliabo_edina_scout` | 11 | **Wellness** (acupuncturists, chiropractors, trainers) | Email + some phone | Edina MN wellness pros. |
| `people_unified-query` | 15 | **Wellness** (chiropractors, massage, yoga, fitness) | Email + phone | Direct queries from people_unified. |
| `tiktok_discovery_aug2026` | 2 | Massage/Bodywork | Email only | TikTok wellness search. |
| `drjerry_zoom_search` | 354 | Mixed healthcare | Mixed | Related to npi_drjerryzoom. |
| `mn-statewide-bulk` | 492 | Mixed | Mixed | Bulk MN scrape. |
| `CPC Edina staff page` | 19 | Church staff | Email only | cpcedina.org leaders. |
| `Mount Olivet Lutheran` | 15 | Church staff | Email only | Staff page. |
| `Girl Gang Chicago` | 11 | Wellness/Community | Email only | Chicago wellness group. |
| `searxng_mn_statewide` | 7 | Mixed | Mixed | SearXNG MN search. |
| `july13_wellness` | 7 | Wellness | Mixed | July 13 wellness search. |

---

## Secondary Source: `public.lead` (6,116 records)

| Pipeline | Count | Professions | Notes |
|----------|-------|-------------|-------|
| `real_estate` | 5,025 | **Real Estate Agents** | SearXNG raw queries. Mostly phone=3333333333 (placeholder), no email. |
| `oliabo_atlanta` | 1,083 | Mixed | Atlanta area. |
| `crypto_intelligence` | 8 | Crypto | Minimal. |

**Note:** `public.lead` real_estate records have placeholder phones and no emails — low contact quality. Use `lead_scraper.oliabo_leads` fastexpert_realtor instead.

---

## Tertiary Source: `lead_scraper.oliabo_edina_leads` (1,979 records)

| Fields | Details |
|--------|---------|
| first_name, last_name, occupation, source_url, role, org, lead_score, status, contact_info (JSONB) | Edina MN wellness professionals. Rich occupation data. |

---

## Query Patterns by Profession

### Nurses / Nurse Practitioners / Healthcare
```sql
-- NPs and RNs with phones
SELECT full_name, phone, city, state, notes
FROM lead_scraper.oliabo_leads
WHERE source = 'npi_drjerryzoom'
  AND (notes ILIKE '%nurse practitioner%' OR notes ILIKE '%registered nurse%')
  AND phone IS NOT NULL
LIMIT 50;

-- All healthcare (NPs, RNs, LPNs, OTs, PTs, Social Workers, Massage)
SELECT full_name, phone, city, state,
       CASE 
         WHEN notes ILIKE '%nurse practitioner%' THEN 'NP'
         WHEN notes ILIKE '%registered nurse%' THEN 'RN'
         WHEN notes ILIKE '%licensed practical nurse%' THEN 'LPN'
         WHEN notes ILIKE '%occupational therapist%' THEN 'OT'
         WHEN notes ILIKE '%physical therapist%' THEN 'PT'
         WHEN notes ILIKE '%social worker%' THEN 'Social Worker'
         WHEN notes ILIKE '%massage therapist%' THEN 'Massage'
         ELSE 'Other Healthcare'
       END as role
FROM lead_scraper.oliabo_leads
WHERE source = 'npi_drjerryzoom'
  AND phone IS NOT NULL
ORDER BY id DESC;
```

### Real Estate Agents
```sql
-- High-quality contacts (email + phone)
SELECT full_name, email, phone, city, state
FROM lead_scraper.oliabo_leads
WHERE source = 'fastexpert_realtor'
  AND email IS NOT NULL
  AND phone IS NOT NULL
ORDER BY id DESC;
```

### Pastors / Ministry Staff
```sql
-- Church staff with emails
SELECT full_name, email, city, state, source
FROM lead_scraper.oliabo_leads
WHERE source IN ('church_staff_directory', 'church staff pastor email|geo:mn_statewide', 'church staff email|geo:mn_statewide')
  AND email IS NOT NULL
ORDER BY id DESC;
```

### Teachers / Education
```sql
-- School district contacts (limited)
SELECT full_name, email, city, state
FROM lead_scraper.oliabo_leads
WHERE source = 'school district contact email|geo:mn_statewide'
  AND email IS NOT NULL;
```

### Wellness / Small Business Owners
```sql
-- Wellness centers
SELECT full_name, email, city, state
FROM lead_scraper.oliabo_leads
WHERE source = 'wellness center email|geo:mn_statewide'
  AND email IS NOT NULL;

-- Health food stores / co-ops
SELECT full_name, email, city, state
FROM lead_scraper.oliabo_leads
WHERE source = 'health food store email|geo:mn_statewide'
  AND email IS NOT NULL;

-- Nonprofits
SELECT full_name, email, city, state
FROM lead_scraper.oliabo_leads
WHERE source = 'nonprofit organization contact email|geo:mn_statewide'
  AND email IS NOT NULL;
```

---

## Got Backup Fit Rationale by Profession

| Profession | Why Got Backup Fits |
|------------|---------------------|
| **Nurses/NPs** | Handle sensitive patient records, medical docs, licensing, CE materials. Multiple jobs/per diem shifts = no centralized employer backup. Device loss = lost charts, licensing issues, career disruption. |
| **Real Estate Agents** | Client contracts, transaction docs, listings, confidential PII across devices. Independent = no IT backup. Device loss = lost commissions, client data, pending deals. |
| **Pastors/Ministry** | Sermon notes, counseling records, congregant PII, church financials, ministry docs. Personal devices across locations = no centralized backup. |
| **Teachers** | Student records, lesson plans, IEPs, confidential edu data. District backup often incomplete. Personal devices for grading vulnerable. |
| **Small Biz Owners** (wellness, contractors, nonprofits) | Bids, contracts, project files, permits, invoices, client records. Independent = no employer IT backup. Device loss = lost contracts, client trust, business continuity. |

---

## Next Actions for Heartbeat Cycles

1. **Rotate sources** — don't hammer same source every cycle
2. **Prioritize by contact quality** — fastexpert_realtor (email+phone) > npi_drjerryzoom (phone) > church_staff (email) > wellness (email)
3. **Track source usage** — log which source/query produced each batch
4. **Dedupe against leads-found.md** — verify new IDs not already in file
5. **Target 5-10 new prospects per cycle** across professions