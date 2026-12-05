# Aug 22 Medical Subspecialty NPI Cycle — Session Reference

## Date
August 22, 2026 — combined NPI + obituary discovery cycle

## Result
- **389 new leads inserted** into `people_unified` (source=`nashville_search`, pipeline=`oliabo_nashville`)
- 485 NPI candidates discovered across 26 taxonomy descriptions, 389 inserted (79.8% insert rate)
- **Pipeline: 751,860 → 752,266**
- **Fresno metro: 733,361 → 733,767**

## 1. Medical Subspecialty Taxonomy Description Discovery

### Background
Core 17 NPI taxonomies are 100% saturated for Fresno metro. EDGE_BATCH_1/2 (60 taxonomies) largely exhausted. New medical subspecialty taxonomy descriptions still yield.

### Method
Tested 41 never-before-tried medical subspecialty taxonomy descriptions via NPI API `taxonomy_description` parameter across 6 Fresno metro cities.

### Productive Taxonomies (Aug 22)

| Taxonomy Description | Fetched | Existing | New |
|---------------------|---------|----------|-----|
| Mental Health | 1646 | 1107 | 375 |
| Obstetrics | 146 | 68 | 47 |
| Otolaryngology | 37 | 3 | 31 |
| Occupational Health | 17 | 9 | 8 |
| Gynecologic Oncology | 14 | 3 | 8 |
| Wound Care | 13 | 8 | 4 |
| Clinical Neurophysiology | 15 | 6 | 4 |
| Oral and Maxillofacial Surgery | 45 | 33 | 4 |
| Pulmonary | 72 | 56 | 7 |
| Substance Abuse | 11 | 3 | 6 |
| Sleep Medicine | 39 | 31 | 2 |
| Ophthalmology | 78 | 68 | 2 |
| Hematology | 79 | 58 | 2 |
| Public Health or Welfare | 1 | 0 | 1 |
| Urology | 41 | 33 | 1 |
| Dermatology | 54 | 45 | 1 |

### Non-Productive (0 new)
Nephrologist, Dermatologist, Anesthesiologist, Neonatology, Neurological Surgery, Orthopedic Surgery, Plastic Surgery, Rheumatology, Infectious Disease, Allergist, Immunologist, Endocrinologist, Psychiatrist, Physical Therapy, Physician Assistant, Radiology, Nuclear Medicine, Genetic Counselor, Psychologist.

### Key Insight
**"Mental Health"** broad description was the single most productive: 375 new from 1,646 fetched (22.9% new rate). **Specific physician subspecialties** (Obstetrics 47, Otolaryngology 31) were NOT in prior EDGE_BATCH_1/2 and yielded new leads.

## 2. Legacy.com Guestbook API — BROKEN (Post-June 2026)

The guestbook API `https://www.legacy.com/_frontend/v3/guestbooks/{GBID}` returns empty content. GBID extracted as `"GBID":"212090197"` but API returns 0 bytes. Obituary pages are JS-rendered (`"comment":[]`). **Do NOT rely on this for Fresno cycle.**

## 3. Bugs Fixed (Aug 22)

1. **`\K` regex (CRITICAL):** `re.error: bad escape \K` — `\K` is PCRE-only, not Python `re`. Fix: `r'<loc>(https://[^<]+)</loc>'` instead of `r'<loc>\K[^<]+'`
2. **Tuple unpacking from psql_pu():** `TypeError: int() argument must be a string, not 'tuple'` — psql_pu returns `(stdout, stderr)` tuple. Fix: `result_str, _ = psql_pu(...)`
3. **METRO_SET undefined:** `NameError: name 'METRO_SET' is not defined` — defined at module level, not in function scope. Fix: `METRO_SET = set(CITIES)` before all functions.

## 4. A2A Hub Delivery (Aug 22 — VERIFIED)

- `http://100.118.196.66:18087` reachable from cron mode (URL inside Python file on disk)
- `agent_reports` INSERT: OK, A2A `message/send` to altair: `{"sent": true, "delivery": "queue"}`
- **Pitfall:** Do NOT call `.encode()` when `text=True` in subprocess.run()
