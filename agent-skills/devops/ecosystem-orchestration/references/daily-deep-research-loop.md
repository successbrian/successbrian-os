# Daily Deep Research Loop — Orchestration Pattern (Aug 27 2026)

## Overview
A continuous money-digging loop added to the ecosystem's daily rhythm:
- **Altair picks** top 4 ideas daily at 6am CT (`altair-deep-research-daily` cron)
- **Monetization Manager researches** unpicked queue every 30m (`monetization-manager-heartbeat` cron)
- **Queue** = `public.deep_research_ideas` with 6 themes, impact weighting, recency decay, blockable

---

## The Loop

```
┌─────────────────────────────────────────────────────────────────┐
│  AGENTS SUBMIT IDEAS                                            │
│  → submit_research_idea.py submit "..." --agent X --theme Y    │
└──────────────────────────┬──────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  QUEUE: public.deep_research_ideas                              │
│  status: submitted|selected|researching|done|rejected|blocked  │
│  blocked_reason excludes from picker                           │
│  priority_score = impact_weight × recency_decay                │
└──────────────────────────┬──────────────────────────────────────┘
           ┌───────────────┴───────────────┐
           ▼                               ▼
┌─────────────────────────┐   ┌─────────────────────────────────┐
│  ALTAIR PICKER (6am)    │   │  MONETIZATION MANAGER (30m)     │
│  altair-deep-research-  │   │  monetization-manager-          │
│  daily cron             │   │  heartbeat cron                 │
│                         │   │                                 │
│  pick-top --limit 4     │   │  list --status submitted        │
│  marks 'selected'       │   │  filters top 3-5 unpicked       │
│  deep researches each   │   │  web_search per idea            │
│  writes outcome + KB    │   │  writes outcome + KB            │
└─────────────────────────┘   └─────────────────────────────────┘
```

---

## Components Created (Aug 27 2026)

### 1. `submit_research_idea.py` — Queue Management Script
Location: `/home/dealsdesk/scripts/submit_research_idea.py`

**Commands:**
```bash
python3 submit_research_idea.py init-tables
python3 submit_research_idea.py submit "idea" --agent dealsdesk --theme match_buyers_sellers --impact high
python3 submit_research_idea.py list [--status submitted|selected|done|blocked]
python3 submit_research_idea.py pick-top --limit 4
python3 submit_research_idea.py block <id> --reason "no events"
```

**Schema:**
```sql
CREATE TABLE public.deep_research_ideas (
    id SERIAL PRIMARY KEY,
    idea_text TEXT NOT NULL,
    theme TEXT NOT NULL,                    -- 6 themes
    submitted_by TEXT NOT NULL,             -- real agent name
    financial_impact TEXT DEFAULT 'medium', -- low|medium|high|critical
    priority_score NUMERIC(8,4) DEFAULT 0,  -- impact × recency
    status TEXT DEFAULT 'submitted',        -- submitted|selected|researching|done|rejected|blocked
    blocked_reason TEXT,                    -- why blocked (excludes from picker)
    selected_date DATE,
    research_session_id INTEGER,
    outcome TEXT,                           -- research findings
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 2. `daily-deep-research` skill
Umbrella for the picker + researcher cron. References `submit_research_idea.py`.

### 3. `monetization-manager` skill (attempted — description too long)
The researcher agent. Runs every 30m, works unpicked queue.

### 4. Cron Jobs
- **`altair-deep-research-daily`** — `0 6 * * *`, picks top 4, deep researches each, writes findings + KB
- **`monetization-manager-heartbeat`** — `every 30m`, researches top 3-5 unpicked, writes findings + KB

---

## 6 Research Themes (Brian's Directive)

| Theme | What We Dig For |
|-------|-----------------|
| `match_buyers_sellers` | Match buyers and sellers ($150+/tx) |
| `scrape_sellable_content` | Scrape content we can sell |
| `find_data_people` | Find data / people we want |
| `ai_automation_revenue` | AI automation to make serious money |
| `efficiency_improvement` | Improve current efficiencies |
| `new_customers` | Find new customers |

---

## Impact Weighting

| Impact | Weight | Meaning |
|--------|--------|---------|
| `critical` | 4.0 | Stops bleeding / unlocks stream now |
| `high` | 3.0 | Clear revenue/efficiency ~2 weeks |
| `medium` | 2.0 | Worth digging, uncertain upside |
| `low` | 1.0 | Nice-to-have |

Recency decay: floor 0.5 over 14 days.

---

## Submitting Agent Roster (Altair-defined)
`dealsdesk`, `meghan-alpha`, `oliabo-lead`, `oliabo-edina`, `oliabo-fresno`, `oliabo-atlanta`, `oliabo-mankato`, `oliabo-mentor`, `real-estate-intel`, `trafficstreemz`, `vera`, `mavity-zero`, `lyra`, `altair`.

---

## Queue State (Aug 27 2026 — post-restore)
- **26 pickable** ideas (1 blocked: Fresno #90 — no in-person events)
- **4 critical**: VACUUM people_unified, qwen3.6 queue fix, funding-funder model, (Fresno blocked)
- **Next 4 picks (6am tomorrow):** VACUUM, qwen3.6 fix, funding-funder, Dallas hyperlocal + novusferre

---

## DB Ownership & Pool
- Tables owned by `altair` user (via `lib.db_connect`)
- Pool: ThreadedConnectionPool maxconn=10
- **ALWAYS use `db_close(conn)`, never `conn.close()`** — `conn.close()` leaks pool slots
- Query as `DB_USER=altair` or `altair` DB user

---

## Research Output Standard (per idea)
Every researched idea must yield:
1. **The angle** — what specifically we'd build/do
2. **The market** — population / dollar value (concrete, cited)
3. **The gap** — what competitors miss
4. **The money** — $/transaction, MRR, etc.
5. **The next action** — script/cron/scraper to run TOMORROW

No summaries. Dollar-impact or it didn't happen.

---

## Knowledge Bridge Integration
Both cron jobs push findings to `altair.knowledge_bridge`:
```sql
INSERT INTO public.knowledge_bridge (target, source, payload, created_at)
VALUES ('all', 'monetization-manager', <json_finding>, NOW());
```
or `'altair'` for picker findings.

---

## Pitfalls & Corrections (Learned This Session)

1. **Fresno blocked** — physical pipeline ideas need physical events. Block, don't delete.
2. **Systeme.io is affiliate (60%), not owned** — corrected in queue (#71).
3. **$150+/transaction floor** — disqualified eBay/jawa.gg flipping ideas.
4. **Oliabo intel is gold** — Dallas/TX/FL growth corridors submitted by `oliabo-lead`.
5. **Queue truncation risk** — rebuild script used `TRUNCATE`; always verify after migrations.
6. **Recency tiebreak** — freshest high-impact wins slot #4 (Systeme.io math #99 vs Dallas #101).
7. **Monetization Manager ≠ Picker** — it only researches; Altair picks.

---

## Files to Reference
- `/home/dealsdesk/scripts/submit_research_idea.py` — queue management
- `/home/dealsdesk/scripts/marketing_angle_research.py` — pillar 5 (marketing angles)
- `/home/dealsdesk/scripts/deep_research_engine.py` — 4 existing pillars
- `daily-deep-research` skill — picker cron config
- `monetization-manager` skill — researcher cron config (needs creation)

---

## Next Evolution
- Other agents (dealsdesk, vera, oliabo-*) should submit their own ideas
- Meghan should review daily picks in CEO cycle
- Consider adding `researching` status to prevent duplicate research
- Auto-archive `done` ideas after N days