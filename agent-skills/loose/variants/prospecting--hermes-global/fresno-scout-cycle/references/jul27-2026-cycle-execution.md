# July 27, 2026 Cycle Execution - A2A Hub Verification

## Hub Poll Results
- **Fleet Known:** 12 agents
- **Fleet Active:** 10 agents
- **Heartbeat:** Clean (status=active)
- **Pending Messages for oliabo-fresno:** 0

## Fleet Composition (Verified)
Known agents: altair, dealsdesk, instagram-scraper, mavity-zero, meghan-alpha, oliabo-drjerry-zoom, oliabo-edina, oliabo-fresno, oliabo-lead, real-estate-intel, oliabo-duluth, oliabo-mankato

Active agents: altair, dealsdesk, instagram-scraper, mavity-zero, meghan-alpha, oliabo-drjerry-zoom, oliabo-edina, oliabo-fresno, oliabo-lead, real-estate-intel

## Pipeline Metrics (people_unified)
| Metric | Count | Source |
|--------|-------|--------|
| Total oliabo_fresno pipeline | 137,504 | people_unified |
| CA-Only Pipeline | 137,043 | people_unified |
| Out-of-State Contamination | 461 | people_unified |
| High-Score (≥50) | 6,120 | people_unified |
| Wellness/MLM/Fitness/Nutrition | 231 | people_unified (occupation field) |

## Data Source Notes
The skill's Pipeline Metrics table shows "Wellness Leads CA: 1,784" - this comes from `lead_scraper.oliabo_leads` in ecosystem_central using notes/keywords matching, NOT from `people.people.occupation` in people_unified.

**Query pattern difference:**
- **ecosystem_central:** `notes ILIKE '%wellness%'` or similar keyword matching
- **people_unified:** `p.occupation LIKE '%wellness%'` — more restrictive

The 1,784 figure in the skill is verified from ecosystem_central, while 231 is from people_unified's occupation field. Both sources are valid but serve different purposes:
- ecosystem_central: Raw lead data with notes field for keyword search
- people_unified: Enriched/categorized leads with explicit occupation field

## Cross-City Contamination (Verified)
| Scout Pipeline | Contamination State | Count |
|----------------|---------------------|-------|
| oliabo_atlanta | CA | 100 |
| oliabo_chicago | CA | 3,458 |
| oliabo_nashville | CA | 1,879 |

All cross-city scouts are offline or blocked for cross-promo (Atlanta has same-day Aug 15 competitor event).