# Daily Deep Research System — Aug 27 2026 Build Notes

## What Was Built

A complete daily loop: agents submit research ideas → Altair scores/picks top 4 by financial impact → each gets deep-researched → findings stored + broadcast to fleet.

### Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `submit_research_idea.py` | `/home/dealsdesk/scripts/` | Submit, list, pick-top, block ideas |
| `deep_research_engine.py` | `/home/dealsdesk/scripts/` | Existing 4-pillar research execution |
| `marketing_angle_research.py` | `/home/dealsdesk/scripts/` | Pillar 5: marketing angles, market sizing, white-space |
| `daily-deep-research` skill | `devops/daily-deep-research/` | Class-level skill documenting the loop |
| Cron `altair-deep-research-daily` | 0 6 * * * | Daily runner (6am CT) |

### Database Tables (owned by `altair` user)

```sql
-- Idea queue
public.deep_research_ideas (
  id, idea_text, theme, submitted_by, financial_impact,
  priority_score, status, selected_date, research_session_id,
  outcome, created_at, blocked_reason
)

-- Marketing angle findings (existing)
public.research_marketing_angles (49 rows, 4 products)
public.research_marketing_findings
```

### The 6 Research Themes

All ideas tagged with one:
- `match_buyers_sellers` — match buyers and sellers
- `scrape_sellable_content` — scrape content we can sell
- `find_data_people` — find data / people we want
- `ai_automation_revenue` — AI automation to make serious money
- `efficiency_improvement` — improve current efficiencies
- `new_customers` — find new customers

### Impact Weighting

| Impact | Weight | Meaning |
|--------|--------|---------|
| critical | 4.0 | Stops bleeding money / unlocks new stream now |
| high | 3.0 | Clear revenue or major efficiency within ~2 weeks |
| medium | 2.0 | Worth digging, uncertain upside |
| low | 1.0 | Nice-to-have |

Recency decay: newer ideas get slight boost (floor 0.5, full decay ~14 days).

### Agent Roster (submitters)

`dealsdesk`, `meghan-alpha`, `oliabo-lead`, `oliabo-edina`, `oliabo-fresno`,
`oliabo-atlanta`, `oliabo-mankato`, `oliabo-mentor`, `real-estate-intel`,
`trafficstreemz`, `vera`, `mavity-zero`, `lyra`, `altair`.

### Key Design Decisions

1. **$150+/transaction floor (Brian, Aug 27)** — eBay/jawa.gg/Craigslist flipping rejected. Every `match_buyers_sellers` idea must target $150+ per deal: funding origination, SaaS affiliate CPA, bulk liquidation pallets, white-label retainers, commercial note sourcing.

2. **Blocked ideas preserved for audit** — Use `submit_research_idea.py block <id> --reason "..."` for physically impossible ideas. `pick-top` excludes `blocked_reason IS NOT NULL` automatically.

3. **No fabrication** — `submitted_by` must be a REAL agent that actually submitted. Test data always truncated after.

4. **Pool-safe DB access** — `lib.db_connect` ThreadedConnectionPool (maxconn=10). ALWAYS `db_close(conn)`, never `conn.close()`.

### Cron Job: `altair-deep-research-daily`

Runs 6am CT daily. Loads `daily-deep-research` + `deep-research-methodology` skills.
- Reads `status='submitted' AND blocked_reason IS NULL`
- Scores by impact weight × recency decay
- Marks top 4 as `selected` with `selected_date = CURRENT_DATE`
- Deep-researches each (web_search + engine)
- Writes findings to `outcome` + `research_marketing_angles` + `knowledge_bridge`
- Reports 4 picks + dollar-impact summary

### Verification (Aug 27)

- `submit_research_idea.py`: 20/20 ad-hoc checks pass (submit, pick-top, block, list, pool safety)
- `marketing_angle_research.py`: 15/15 ad-hoc checks pass (pool-safe batch insert, 4 products, 49 rows)
- Tables clean: `deep_research_ideas` ready (0 rows), `research_marketing_angles` = 49 rows

### Current Queue (Aug 27 after rebuild)

| Theme | critical | high | medium |
|-------|----------|------|--------|
| efficiency_improvement | 2 | 2 | — |
| new_customers | 1 | 2 | — |
| match_buyers_sellers | 1 | 4 | 1 |
| find_data_people | — | 2 | — |
| scrape_sellable_content | — | 2 | — |
| ai_automation_revenue | — | 2 | 1 |
| **Total** | **4** | **14** | **2** |

Top 4 tomorrow: VACUUM people_unified, qwen3.6 queue fix, funding-funder origination, 84K Fresno (blocked → next high).

### Known Blockers for Deep Research Quality

- SearXNG flakiness (dead watchdog, qwen3.6 lead leak) throttles all web search
- Custom-search-engine phases 1-4 planned but not built

### Next Actions

1. Fix qwen3.6_task orphaned queue (live data loss, ~2 multi-name leads/day)
2. VACUUM ANALYZE people_unified (205M rows, COUNT timeout blocks auditing)
3. Build custom-search-engine phases 1-4 (circuit breakers + token buckets + fallback)
4. Nudge agent roster to submit their own ideas (not just Altair seeding)

### Files Created This Session

- `/home/dealsdesk/scripts/submit_research_idea.py` (224 lines)
- `/home/dealsdesk/scripts/marketing_angle_research.py` (347 lines, pool bug fixed)
- `/home/successbrian/.hermes/profiles/altair/skills/devops/daily-deep-research/SKILL.md`
- Cron job: `altair-deep-research-daily` (job_id: 53622b88f326)