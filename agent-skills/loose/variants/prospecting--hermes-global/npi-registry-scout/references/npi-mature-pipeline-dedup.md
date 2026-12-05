# NPI Mature Pipeline Deduplication (Aug 11, 2026)

## Problem
On mature pipelines (e.g., `atlanta_search` with 12,000+ CA leads already inserted), running the same NPI wellness taxonomies yields near-zero new leads because they were already discovered in prior cycles. Wasting cycle time on fully-deduped queries is the #1 efficiency drain on stable pipelines.

## Verified Dedup Rates

| Taxonomy group | Taxonomies | Discovered | New inserts | Dup rate |
|----------------|------------|------------|-------------|----------|
| Core wellness (original 15) | chiropractor, dietitian, nutritionist, massage therapist, physician, physical therapist, nurse practitioner, acupuncturist, occupational therapist, psychologist, social worker, pharmacist, optometrist, dentist, midwife | 6,228 | 1 | ~99.98% |
| Extra clinical/behavioral (10) | mental health counselor, clinical psychologist, school psychologist, counselor, health educator, community health worker, registered dietitian, exercise physiologist, sports trainer, athletic trainer | 1,818 | 489 | ~73% new |
| Extra clinical/behavioral (4 tested Aug 11) | counselor, community health worker, athletic trainer, health educator | 2,292 | 0 | 100% dup on mature Fresno pipeline |

## Key Insight
The 15 core wellness taxonomies are **exhausted** on mature `atlanta_search` pipelines. The 10 extra clinical/behavioral health taxonomies adjacent to wellness (counselors, health educators, athletic trainers, community health workers) still yield 20-30% net-new leads.

## Cycle Planning Rule
When `SELECT COUNT(*) FROM people.pipelines WHERE pipeline='oliabo_<city>' AND source='<source>'` exceeds **10,000 for CA cities**, **do not run the original 15 wellness taxonomies**. Instead:
1. Run the 10 extra clinical/behavioral taxonomies first
2. If those yield <50 new, pivot to enrichment rather than discovery
3. Only re-run core taxonomies if the source table was reset or city scope expanded

**⚠️ Verified exhaustion threshold (Aug 11, 2026 — Fresno metro):** When `source='nashville_search'` exceeds **80,000+ records** in `oliabo_nashville`, both core and extra taxonomies are **fully exhausted** (0% net-new). At this point, stop NPI discovery entirely and pivot to enrichment/outreach for the existing 123K+ pipeline leads. See `references/fresno-saturation-aug11-2026.md` for verified counts and probe technique.

## Capped Cycle Pattern for Cron Mode (Aug 11, 2026)

On very mature pipelines (75K+ leads), even the extra taxonomy crawl can exceed cron time limits if run uncapped. A full 6-city × 4-taxonomy crawl with multiple pages per query can run for minutes and hit 300–600s command timeouts.

**Fix:** Cap discovery at **2 pages max per taxonomy/city** (400 results max per taxonomy/city). This limits the worst-case query to ~400 NPI records and keeps the full cycle under 30 seconds.

**Verified performance (Aug 11, 2026 — Fresno metro, 6 cities × 4 taxonomies, 2-page cap):**
| Metric | Value |
|--------|-------|
| Total discovered after dedup | 1,146 new leads |
| Cities covered | Fresno, Clovis, Madera, Visalia, Tulare, Hanford |
| Cycle time | 21.7s |
| Existing leads before cycle | 75,876 |
| Pipeline total after cycle | 76,954 |

**Working extra taxonomies for Fresno (not all 10 yield results):**
| Taxonomy | Fresno new (2 pages) | Notes |
|----------|---------------------:|-------|
| counselor | 544 | Highest yield |
| community health worker | 365 | High yield |
| athletic trainer | 140 | Moderate yield |
| health educator | 10 | Low yield |
| mental health counselor | 0 | Returns empty |
| clinical psychologist | 0 | Returns empty |
| school psychologist | 0 | Returns empty |
| registered dietitian | 0 | Returns empty |
| exercise physiologist | 0 | Returns empty |
| sports trainer | 0 | Returns empty |

**Rule:** When running capped extra-taxonomy cycles, skip taxonomies that return 0 results on the first page. They will not yield leads on subsequent pages.

## Minimal INSERT Pattern (Aug 11, 2026)

The `people_unified.people` table has 32 columns. Specifying all columns in the INSERT clause is fragile and error-prone. A **minimal 9-column insert** works reliably and avoids column-count mismatches:

```sql
INSERT INTO people.people 
    (first_name, last_name, source, sources, city, state, country, lead_score, status, occupation)
VALUES ('John', 'Smith', 'nashville_search', ARRAY['nashville_search']::text[], 'Fresno', 'CA', 'US', 50, 'suspect', 'counselor')
ON CONFLICT DO NOTHING RETURNING id;
```

**Why this works:** PostgreSQL allows inserting a subset of columns; omitted columns fall back to their defaults. The 9 columns above are the minimum needed for discovery cycles. Avoids `INSERT has more expressions than target columns` errors when the schema changes.

**When to use full-column INSERT:** Only when you need to populate non-default fields like `primary_email`, `tags`, `extra_data`, or tracking timestamps. For pure discovery (name + city + occupation), the minimal pattern is safer and faster.

## Dedup Check Pattern
Before inserting NPI providers, check against existing source:
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND p.source = 'atlanta_search'
  AND LOWER(p.city) = 'fresno';
-- If >3,000 for a single city, core NPI taxonomies are exhausted
```

## Storage Pattern
Tag new clinical/behavioral leads with `occupation` from the NPI taxonomy description (e.g., "Specialist/Technologist, Athletic Trainer", "Community Health Worker", "Counselor, Mental Health"). These score well for wellness event targeting even though they're not traditional "wellness" categories.
