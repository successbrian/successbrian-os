# Atlanta Metro NPI Crawl — July 7, 2026

## Primary Lead Source: NPI Registry API

The single highest-ROI source for the Atlanta metro is the NPI Registry API at
`https://npiregistry.cms.hhs.gov/api/`. Free, no auth, returns every licensed
healthcare provider with name, phone, taxonomy, and address.

### Strategy: 78 Cities × 16 Taxonomies

Iterate metro cities × wellness-adjacent taxonomy categories.

**Cities (78 total):** Atlanta, Alpharetta, Marietta, Roswell, Sandy Springs,
Johns Creek, Smyrna, Dunwoody, Brookhaven, Peachtree Corners, Gainesville,
Kennesaw, Woodstock, Canton, Cumming, Lawrenceville, Duluth, Suwanee, Norcross,
Lilburn, Snellville, Decatur, Stockbridge, McDonough, Fayetteville, Peachtree
City, Newnan, Douglasville, Covington, Conyers, Stone Mountain, Tucker,
Chamblee, College Park, East Point, Hapeville, Union City, Fairburn, Riverdale,
Jonesboro, Morrow, Forest Park, Buford, Flowery Branch, Braselton, Winder,
Dacula, Grayson, Loganville, Monroe, Ellenwood, Lithonia, Vinings, Mableton,
Austell, Powder Springs, Hiram, Dallas, Villa Rica, Carrollton, Cartersville,
Acworth, Palmetto, Tyrone, Griffin, Hampton, Locust Grove, Barnesville, Social
Circle, Ball Ground, Holly Springs, Waleska, Redan, Belvedere Park, Scottdale,
North Decatur, North Druid Hills, Candler-McAfee

**Taxonomies (16):** physician, chiropractor, nurse practitioner, registered
nurse, physical therapist, massage therapist, acupuncturist, nutritionist,
dietitian, pharmacist, optometrist, psychologist, social worker, midwife,
occupational therapist, licensed practical nurse

### Results

| Metric | Value |
|--------|-------|
| API calls | 1,248 |
| Raw providers found | 24,846 |
| Wellness-adjacent (filtered) | 21,771 |
| Unique (phone-deduped) | 13,602 |
| Cities with providers | 78 of 78 |
| Leads inserted to oliabo_leads | 13,609 (new) |
| Leads inserted to people_unified | 19,395 |

### Top Provider Categories

| Category | Count |
|----------|-------|
| Pharmacist | 3,288 |
| Physical Therapist | 2,985 |
| Nurse Practitioner, Family | 2,523 |
| Chiropractor | 1,828 |
| Social Worker, Clinical | 1,699 |
| Occupational Therapist | 1,569 |
| Massage Therapist | 797 |
| Nurse Practitioner | 788 |
| Optometrist | 737 |
| Dietitian, Registered | 725 |

### Top Cities by Lead Density

| City | Leads |
|------|-------|
| Atlanta | 11,053 |
| Marietta | 759 |
| Decatur | 558 |
| Alpharetta | 549 |
| Lawrenceville | 506 |
| Roswell | 499 |
| Cumming | 412 |
| Duluth | 376 |
| Woodstock | 348 |
| Kennesaw | 330 |

## Secondary Source: Legacy.com AJC Obit Sitemap

```
https://www.legacy.com/obituaries/atlanta/obituary-sitemap.xml
```

- 10,000 entries, same format as Tennessean sitemap
- No `<news:title>` — names from URL path
- **All are deceased** — mark `status='deceased'` immediately
- Not actionable for outreach but useful for geographic awareness

## Pipeline Status After This Cycle

| Status | Count |
|--------|-------|
| New (phone-verified, ready for outreach) | 13,609 |
| Deceased (no-contact) | 10,000 |
| Pending (name-only, needs enrichment) | 36 |
| **Total Atlanta metro** | **23,645** |

## Recommended Next Cycle Actions

1. **Phone outreach** to 13,609 NPI providers — these are real, licensed
   healthcare professionals with verified phone numbers across 78 Atlanta
   metro cities
2. **Enrich 36 pending** name-only leads (Echovita obituaries) through
   Meghan's pipeline
3. **Focus on high-value categories** for first outreach wave: Massage
   Therapists (797), Chiropractors (1,828), Dietitians (725), Acupuncturists
   (203) — most likely to attend wellness events
4. **Future expansion**: Church staff directories, fitness studios, yoga
   studios, and Craigslist Atlanta could supplement localized leads
