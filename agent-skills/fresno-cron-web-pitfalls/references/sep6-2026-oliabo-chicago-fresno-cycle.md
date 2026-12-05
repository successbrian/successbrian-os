# September 6, 2026 — Oliabo Chicago Scout Cycle for Fresno Metro

## Session Overview
**Agent:** oliabo-chicago (cross-city scout for Fresno)  
**Event:** Dream Big Fresno — August 15, 2026  
**Pipeline:** `oliabo_chicago` → `people_unified.people` with `source='chicago_search'`  
**Territory:** Fresno, Clovis, Madera, Visalia, Tulare, Hanford (75-mile radius)

## Final Results
| Metric | Value |
|--------|-------|
| Pipeline before | 919,605 |
| Pipeline after | 919,663 |
| Gross growth | +58 |
| Garbage cleaned | -5 |
| **Net new leads** | **53** |

## New Leads by Source
| Source | Count | Type | Cities |
|--------|-------|------|--------|
| `web_theravive` | 49 | Counselors/therapists (LCSW, LMFT, LPCC) | All 6 Fresno metro cities |
| `chicago_search` (orphan) | 1 | Jessica Bishop — Marriage & Family Therapist (NPI: 1821905316) | Fresno |
| `chicago_search` (web) | 3 | Dennis Ulrich (Fresno/Clovis), Kelly Colón (Clovis) | Fresno, Clovis |

## Saturation Confirmed — All Major Sources Exhausted

| Source | Status | Evidence |
|--------|--------|----------|
| **NPI Registry API** | Fully saturated | 0 new from 9 spot-check queries (3 cities × 3 taxonomies: chiropractor, nutritionist, massage therapist); 197 providers fetched, 197 in DB, 100% dup rate |
| **Wellness.com** | Fully saturated | 331 candidates across 6 taxonomies × 6 cities, 0 net-new after cross-source dedup |
| **Meetup.com** | Only duplicates | All extracted names from `__NEXT_DATA__` matched existing leads in `people_unified` |
| **FindYourTrainer.com** | 0 new with strict filtering | JSON-LD Person blocks extracted; strict credential/business-name filtering yielded 0 novel leads |
| **Direct business sites** | 0 new with strict h2-only extraction | Blue Moon Yoga, Four Corners Yoga — heading extraction with strict validation yielded 0 novel |
| **Healthgrades** | 0 new | Directory pages need specific profile URLs; directory pages return 404 or JS shells |
| **Intently.co** | 0 new with strict filtering | Chiropractor emails extracted; strict name validation rejected all |
| **ThreeBestRated** | 0 new with strict filtering | JSON-LD ItemList extraction; business-name suffix filtering rejected all |

## Theravive.com — Only Viable New Lead Source

**Discovery Pattern:**
```python
# URL pattern per city
url = f"https://www.theravive.com/cities/ca/{city.lower()}.aspx"

# Extraction: credential-based regex on HTML
creds = re.findall(r'>([A-Z][a-z]+ [A-Z][a-z]+),?\s*(LCSW|LPCC|LMFT|LMHC|LPC)<', html)

# Only 2-word names with valid credentials pass
# 49 new leads across all 6 Fresno metro cities
```

**Why it works:**
- Static HTML (no JS rendering)
- Credential suffixes (LCSW, LMFT, LPCC) provide high-confidence person validation
- Names appear in structured format: "First Last, CREDENTIAL"
- Covers all 6 Fresno metro cities

**Limitation:** Name-only leads — no email/phone. Requires downstream enrichment.

## Orphan Reconciliation
- **chicago_search orphans:** 0 (Jessica Bishop was the only orphan, now linked)
- **All-sources orphans:** 0 (pipeline already comprehensive — 919,663 CA leads)
- **Note:** When pipeline exceeds 900K leads, orphan reconciliation yields diminishing returns

## Garbage Filtering — Critical Patterns

**Business/Location names that leak through basic validation:**
```python
FALSE_POSITIVES = {
    'hyde park', 'rancho cucamonga', 'laguna hills', 'los altos',
    'pacific grove', 'la jolla', 'las brisas', 'aliso viejo',
    'family therapy', 'family therapist', 'united states', 'yeshiva davis',
    'medical and', 'pressure perfect', 'thai day', 'and facial',
    'bella control', 'advanced nutrition', 'herbalife distr',
    'vidasana international', 'tmii representative', 'christine therapist',
    'yvette therapy', 'renaissance spa', 'timothy cmt', 'carmona therapist',
    'hutson therapist', 'sara therapist', 'mobile therapy', 'healing massage',
    'james massage', 'darrin dutra', 'russell pa-c', 'mark newsom',
    'darris dutra', 'brian beaudry', 'tim kopper', 'timothy kopper',
    'dellinger corporation', 'jennifer dellinger', 'david grilione',
    'griffin pa-c', 'james sikora', 'stephen mcnaughton', 'richard garabedian',
    'scott chamberlain', 'alan zenimura', 'grzybicki certified',
    'jennifer ncbtmb', 'nichols certified', 'amelia massage',
    'michelles massage', 'yvette therapy'
}

BUSINESS_SUFFIXES = {'inc', 'inc.', 'llc', 'llp', 'corp', 'corporation', 'group', 
                     'associates', 'partners', 'company', 'co.', 'enterprises',
                     'holdings', 'international', 'services', 'solutions', 'systems',
                     'technologies', 'clinic', 'center', 'medical', 'health', 
                     'wellness', 'spa', 'massage', 'therapy', 'fitness', 'yoga',
                     'pilates', 'studio', 'acupuncture', 'chiropractic', 'nutrition',
                     'dietitian', 'physical', 'rehabilitation', 'sports', 'medicine'}
```

**First-name location prefixes to reject:**
```python
{'san', 'los', 'las', 'la', 'new', 'port', 'fort', 'lake', 'mount', 'st', 'santa', 'el', 'del', 'de'}
```

## Key Learnings for Cron-Mode Fresno Discovery

1. **Theravive.com is the ONLY source yielding novel leads** when NPI/Wellness.com/Meetup are saturated
2. **Strict 2-word name validation + credential suffix check** eliminates 99% of garbage
3. **Pipeline at 900K+ leads = orphan reconciliation exhausted** — no unlinked Fresno metro people remain
4. **Healthgrades directory pages don't work** — need specific provider profile URLs (not discoverable via cron)
5. **All yoga/wellness business sites saturated** — repeat scraping yields 0 novel leads
6. **A2A reporting requires `from` param** (not `sender`), single-string `message` payload

## Reporting Delivered
- ✅ A2A hub → `altair` (message/send with `from` parameter)
- ✅ `lead_scraper.agent_reports` in `ecosystem_central` (via `memory_writer` TCP + PGPASSFILE)

## Recommendation
Pivot to enrichment of existing phone-only leads or await Meghan's people-scout enrichment pipeline for the 49 Theravive counselor leads (currently name-only, no email/phone).