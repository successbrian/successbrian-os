# Monetization Manager Cron Job — Integration Details (Aug 27 2026)

## Cron Job: `monetization-manager-heartbeat`

**Job ID:** `7773a024fb3e`
**Schedule:** `every 30m`
**Deliver:** `telegram`
**Skills loaded:** `monetization-manager`, `deep-research-methodology`
**Toolsets:** `web`, `terminal`, `file`
**Next run:** `2026-08-27T17:34:58.696562-05:00`

---

## Prompt Summary

The cron runs this prompt every 30 minutes:

1. **Read queue** — `python3 submit_research_idea.py list --status submitted`
2. **Filter** — top 3-5 unpicked by priority_score (critical → high, recency tiebreak)
3. **Research** — 2-3 web_search queries per idea
4. **Store** — `UPDATE public.deep_research_ideas SET outcome=%s WHERE id=%s` (DB_USER=altair, use db_close)
5. **Broadcast** — INSERT into `public.knowledge_bridge` (target='all', source='monetization-manager')
6. **Report** — tight summary with angle, market, gap, money, next action

---

## Integration with Daily Picker

| Aspect | Altair Picker (6am) | Monetization Manager (30m) |
|--------|---------------------|----------------------------|
| Role | Picks top 4 | Researches unpicked |
| Cron | `altair-deep-research-daily` | `monetization-manager-heartbeat` |
| Output | Deep research on 4 selected | Findings on 3-5 unpicked |
| Status change | `submitted` → `selected` | Writes `outcome`, keeps `submitted` |
| Knowledge bridge | Source: `altair` | Source: `monetization-manager` |

---

## Queue State at Launch (Aug 27 2026)

- **26 pickable** (status='submitted', blocked_reason IS NULL)
- **1 blocked** (#90 Fresno — no in-person events)
- **3 critical**: VACUUM people_unified, qwen3.6 queue fix, funding-funder model
- **Next 4 picks tomorrow**: VACUUM, qwen3.6 fix, funding-funder, Dallas hyperlocal (#101)
- **Monetization Manager will research** #100 (Top 400 cities), #99 (Systeme.io math), #98 (Systeme.io migration), #97 (underserved niches), #96 (vibecode portfolio) — the 5 highest unpicked highs

---

## DB Commands Used

```bash
# Read queue
cd /home/dealsdesk/scripts && python3 submit_research_idea.py list --status submitted

# Write finding (altair user, db_close not conn.close)
cd /home/dealsdesk/scripts && DB_USER=altair python3 -c "
import sys; sys.path.insert(0,'/home/dealsdesk/scripts')
from lib.db_connect import db_connect, db_close
c=db_connect(); cur=c.cursor()
cur.execute('UPDATE public.deep_research_ideas SET outcome=%s WHERE id=%s', (<finding>, <id>))
c.commit(); db_close(c)"

# Knowledge bridge insert
# (uses same altair DB connection)
```

---

## Pitfalls Observed

1. **Don't use `conn.close()`** — leaks pool (maxconn=10). Use `db_close(conn)`.
2. **Block, don't delete** — Fresno idea blocked, not deleted, preserves history.
3. **Only research `submitted` + unblocked** — picker marks `selected`; MM must skip those.
4. **Cite sources** — every market number needs a URL (census, industry report, pricing page).
5. **Next action required** — research without tomorrow-action is entertainment.
6. **Empty queue = silent exit** — don't invent ideas.