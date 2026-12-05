# Sep 5, 2026 — Oliabo Chicago Search Cycle for Fresno Metro

## Cycle Summary
Ran Oliabo Chicago scout cycle targeting Fresno metro (Dream Big Fresno, Aug 15, 2026) under NPI-saturated conditions.

| Metric | Count |
|--------|-------|
| Orphans reconciled (NOT IN on people.pipelines) | 1,560 |
| Wellness web leads inserted (Blue Moon, Four Corners, Zen Den, Theravive) | 2 |
| Meetup.com leads inserted | 27 |
| **Total new pipeline links** | **1,589** |
| Pipeline `oliabo_chicago` total (after) | 919,359 |
| `chicago_search` source in CA (total) | 18,274 |

## Key Findings

### 1. NPI Registry API — FULLY SATURATED at DB Level
- API returns 793 results across 25 queries (6 cities × 5 taxonomies, limit=50)
- But 0 net-new after DB dedup — all providers already in `people_unified`
- Saturation is at DATABASE level, not API level
- Orphan reconciliation is the highest-yield pivot

### 2. Wellness Business Sites — EXHAUSTED
| Source | Status | Notes |
|--------|--------|-------|
| Blue Moon Yoga | EXHAUSTED | 59 names, all in DB under `atlanta_search`, `fresno_web_aug28`, `nashville_search` |
| Four Corners Yoga | EXHAUSTED | All names already in DB |
| Zen Den Studio | EXHAUSTED | 5 names already in DB as `zen_den_studio` |
| Theravive.com | EXHAUSTED | Counselor names already in DB |
| Rooted Heart Yoga | Low yield | ~1 name, text extraction needed |

**Lesson:** Repeat scraping of same wellness sites yields 0 new leads once cross-source dedup is applied.

### 3. Meetup.com — VIABLE NEW SOURCE
- `__NEXT_DATA__` JSON script tag contains `memberName` keys
- Recursive walk extracts real person names
- **27 new leads** from Fresno-area wellness/business/MLM groups
- Must filter: Minneapolis ZIP strings, organization names, single-word names
- Real names found: Shubhit Sinha, Jessica Nunez, Candice Lundberg, Lauree Ovshak, Mikael Morrell-Stinson, etc.

### 4. FindYourTrainer — NOT VIABLE WITHOUT ENRICHMENT
- 2,800+ JSON-LD Person blocks extracted
- >99% are business names with credential suffixes (ACE-CPT, NASM-CPT, CPT, etc.)
- Strict filtering yields near-zero real individuals
- Not recommended as primary source without dedicated enrichment pipeline

### 5. Healthgrades Profile Pages WORK
- Individual profile pages serve static HTML
- Name in `<title>`: "Dr. First Last, MD - Specialty in City, CA | Healthgrades"
- Directory pages return 404
- Use `site:healthgrades.com "Dr." "Fresno" "MD"` to find profiles, then cURL

### 6. Orphan Reconciliation — FAST PATH
- `NOT EXISTS` against `people.people` (200M+ rows) times out at 60s+
- `NOT IN` against `people.pipelines` (~900K rows) completes in ~5s
- Pattern: `p.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_chicago')`
- 1,560 links in 64s for `oliabo_chicago` pipeline

## Delivery
- ✅ A2A hub: `message/send` to `altair` — `{"sent": true, "delivery": "queue"}`
- ✅ PostgreSQL `lead_scraper.agent_reports` (`ecosystem_central`, `memory_writer`) — INSERT confirmed