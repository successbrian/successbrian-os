# Sep 01, 2026 — Oliabo Chicago Search Cycle for Fresno Metro

## Cycle Summary
- **Agent:** oliabo-chicago
- **Pipeline:** `oliabo_chicago` (source: `chicago_search`)
- **Territory:** Fresno metro 75-mile radius (24 cities)
- **Event:** Dream Big Fresno — Aug 15, 2026

## NPI Discovery
- 25 wellness/medical taxonomies × 24 cities × 2 skip pages = 1,200 queries
- 4,042 providers fetched
- 732 candidates after Python-side dedup
- 156 net-new inserted
- Dup rate: 82% (high saturation, not exhausted)
- All leads phone-only, lead_score=55, status=suspect

## Web Discovery
| Source | Candidates | New Inserted |
|--------|-----------|--------------|
| Blue Moon Yoga (`/meet-the-team/`) | 57 | 57 |
| Four Corners Yoga (`/our-team`) | 13 | 13 |
| Meetup.com | 0 | 0 |
| findyourtrainer.com | 0 | 0 |
| BBB.org | 0 | 0 |
| **Total** | **70** | **70** |

## Key Technical Findings
- Full Chrome UA required for Blue Moon Yoga and Four Corners Yoga (minimal UA → HTTP 406)
- Extraction: h1–h6 headings + JSON-LD `application/ld+json` Person/name fields
- psycopg2 per-row INSERT with `NOT EXISTS` + `ON CONFLICT DO NOTHING` works reliably
- Source-filtered dedup set query (`WHERE source='chicago_search'`) returns in <2s
- Orphan reconciliation: 0 unlinked `chicago_search` records in Fresno metro

## Pipeline State
- Total `oliabo_chicago` pipeline: 900,631
- `chicago_search` source in Fresno metro: 15,934
- With phone: 11,890
- With email: 129 (mixed quality)

## A2A Delivery
- Delivered to `altair` via `message/send` (sent: true, delivery: queued)
- Saved to `lead_scraper.agent_reports` (ecosystem_central)
