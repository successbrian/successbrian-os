# Aug 23 2026 — NPI Full Saturation Update

## Status: FULLY SATURATED

All NPI Registry API discovery for Fresno metro (75-mile radius: Fresno, Clovis,
Madera, Visalia, Tulare, Hanford) is **fully saturated as of Aug 23, 2026**.

### What was tested

| Source | Queries | New Found |
|--------|---------|-----------|
| Original full cycle (npi_full_cycle.py) | 684 (57 taxa × 6 cities × 2 pages) | 147 |
| v3_fixed re-run (30 productive taxa) | 360 | 854 (includes 147 above) |
| Edge medical subspecialties | 144 (12 taxa × 6 cities × 2 pages) | 0 |
| ZIP code search | 78 (65 ZIPs × 1 page) | 0 |
| NPI-2 organizations | 11 | 0 |
| **Total unique new** | **~1,277** | **854** |

### Taxonomies exhausted (all return 0 new)

**Core (17):** chiropractor, nutritionist, dietitian, massage therapist,
acupuncturist, physical therapist, occupational therapist, nurse practitioner,
psychologist, social worker, midwife, physician, physician assistant, pharmacist,
optometrist, registered nurse, licensed practical nurse

**Edge (60+):** Internal Medicine, Family Medicine, Emergency Medicine,
Psychiatry, Clinical Psychologist, Psychotherapist, Behavioral Medicine,
Substance Abuse, Counselor, Community Health Worker, etc.

**Medical subspecialties (12):** Otolaryngology, Occupational Health, Obstetrics,
Gynecologic Oncology, Clinical Neurophysiology, Oral & Maxillofacial Surgery,
Wound Care, Pulmonary Disease, Sleep Medicine, Hematology, Urology,
Public Health/Welfare

### Pipeline state

```
Total pipeline:        753,934
nashville_search CA:   122,138
NPI providers added:   854 (Aug 23 cycle)
```

### Web discovery in cron mode (updated Aug 23)

| Source | Result | Notes |
|--------|--------|-------|
| `web_search` TOOL (DuckDuckGo) | ⛔ Unreliable | Returns generic/Wikipedia results; DDGSException "No results" for targeted MLM searches |
| Bing (curl) | ⛔ URL extraction broken | All result URLs are `bing.com/ck/a` redirect links; regex extraction fails |
| MLM company locators (Arbonne, doTERRA, Young Living, Avon) | ⛔ Blocked | 403, JS-rendered, or 530 bytes |
| Craigslist | ⛔ Blocked | HTTP 403/429 |
| Church directories | ⛔ No contact info | Staff pages JS-rendered or return 406/404 |
| Business websites | ⛔ Blocked | Cloudflare/403 on yoga studios, gyms, wellness clinics |
| Browser tool | ⛔ Unavailable | Chromium not installed in cron environment |
| Blue Moon Yoga | ✅ 1 email | `molly@bluemoonyogafresno.com` (instructor page inaccessible) |

### Recommendation

**Pivot to enrichment-only.** All NPI providers in Fresno metro are already in
`people_unified`. Focus on:
1. Phone-to-email enrichment for existing name-only leads
2. Social media vetting (holehe, maigret) on existing leads
3. Direct outreach to NPI providers with existing phone numbers
