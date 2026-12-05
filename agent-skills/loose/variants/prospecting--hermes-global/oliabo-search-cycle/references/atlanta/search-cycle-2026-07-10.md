# Jul 10, 2026 — Atlanta Search Cycle

## Pipeline Mass Growth
- Pipeline jumped from 31,627 → **406,619 suspects** (+375K) since Jul 7
- Sources: FEC donor records (5,576 sampled), thatsthem relative (507), NPI (742), legacy AJC (346)
- Avg lead_score: 82.3 — 372,793 strong (70-89), 17,902 medium (50-69)
- The prior organic-growth baseline (~15-20/day) is irrelevant at this scale

## Pipeline INSERT Blocked (Critical)
- `people.pipelines` INSERT times out for ALL approaches at 406K rows:
  - Single-row `psql -c "INSERT ..."` — times out after 120s
  - `psycopg2.extras.execute_values` with page_size=500 — times out
  - With or without `ON CONFLICT DO NOTHING` — same result
- Root cause: no index on `(pipeline, status, person_id)` — full table scan on every INSERT
- Workaround: new leads go into `people.people` + `people.emails` but NOT `people.pipelines`
- Until an index is added or the table is archived, pipeline linking from cron is broken

## New Lead Discovery: Marietta FBC
- Found via direct URL probing: `mariettafbc.org/staff` (Squarespace v7, Marietta GA)
- **Squarespace gallery + text block pattern** — names in `alt` attributes on gallery images, emails in separate `<p>` block with `mailto:` links
- 18+ staff identified; 3 inserted (Elizabeth Coan, Melba Lehman, Amy Luna)
- Emails: ecoan@mariettafbc.org, melbalehman@gmail.com, aluna@mariettafbc.org

## Churches Tested (No Yield)
- cliftonumc.org/staff — 1 generic email only
- fbcdecatur.com/leadership — 1 human email, rest facility/kitchen staff
- fbcw.org/staff — JS-rendered, no emails in HTML
- peachtree.org/leadership — only user@domain.com placeholder
- buckheadchurch.org/staff — no emails in HTML
- northpoint.org/leadership-teams — no emails in HTML

## A2A Hub State
- 9 active agents (down from 10 at Jul 7 20:34 UTC)
- Pending messages: 410 (up from 22 at Jul 7 20:34 — backlog accumulating)
- Scenario A (already active on hub, no re-registration)
- Report delivered to meghan-alpha
