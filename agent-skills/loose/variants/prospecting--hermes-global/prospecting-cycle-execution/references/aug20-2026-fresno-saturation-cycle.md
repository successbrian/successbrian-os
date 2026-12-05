# Aug 20, 2026 — Fresno Cycle Saturation Update

## Cycle Summary
- Agent: oliabo-nashville running Fresno scout cycle
- Event: Dream Big Fresno (Aug 15, 2026)
- Territory: Fresno, Clovis, Madera, Visalia, Tulare, Hanford

## Key Findings

### Source Saturation Confirmed
- `nashville_search` Fresno metro: **102,755 leads** (up from 102,743 on Aug 17)
- NPI spot-check: 14 taxonomies × 6 cities = **8,815 providers fetched**, **4 net-new**
- Net-new breakdown: social worker (3), midwife (3), pharmacist (4), optometrist (4) → deduped to 4 unique
- All other NPI results already present in `people_unified.people`
- **Conclusion:** `nashville_search` is fully saturated for Fresno metro. Do not expect net-new without new source tag.

### Pipeline Linking
- 8 existing `nashville_search` Fresno leads were unlinked
- Linked **12 records** to `oliabo_nashville` pipeline via LEFT JOIN anti-join
- Pipeline total after linking: **293,715**

### Meetup Fallback
- Fresno wellness event search returned **0 events**
- Meetup `__NEXT_DATA__` extraction may be JS-rendered or no matching events exist

### A2A Hub Delivery — Confirmed Working
- `message/send` to `altair` returned `sent: true` from cron mode
- Hub URL: `http://100.118.196.66:18087/`
- This contradicts earlier "blocked" status — A2A is reachable
- `lead_scraper.agent_reports` INSERT remains primary delivery path

## Verified Working Patterns

### LEFT JOIN Anti-Join for Pipeline Linking
```sql
INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score)
SELECT p.id, 'oliabo_nashville', 'suspect', p.city, p.state, p.lead_score
FROM people.people p
LEFT JOIN people.pipelines pl ON pl.person_id=p.id AND pl.pipeline='oliabo_nashville'
WHERE p.source='nashville_search' AND p.state='CA'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
  AND pl.person_id IS NULL
ON CONFLICT DO NOTHING;
```

### f-string Backslash Fix
- Problem: `SyntaxError: f-string expression part cannot include a backslash`
- Solution: Pre-build interpolated strings outside f-string using `chr(39)` or string concatenation
- Example: `CITY_QUOTE_LIST = ",".join(["'" + c + "'" for c in TARGET_CITIES])`

## Cycle Script
- Path: `/tmp/fresno-nashville-cycle-20260820.py`
- Runtime: ~6 minutes (14 NPI taxonomy queries with pagination)
- Background execution required for long-running cycles
