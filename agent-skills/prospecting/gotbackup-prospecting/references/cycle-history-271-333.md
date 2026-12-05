# Got Backup — Cycle History #271-#333

Archived from SKILL.md on 2026-08-11 (Cycle #334) to keep SKILL.md under the 100KB limit.

## Key Milestones

| Cycle | Milestone | Details |
|-------|-----------|---------|
| #333 | 🏫 School Staff vertical launch | Chanhassen District 112, 4 staff deployed, 60+ available |
| #332 | Edina core cluster | Erik Baker, Jessie Dahlheimer, Karen Marcouiller deployed |
| #331 | Profession diversity push | 7 professions, 6 cities |
| #330 | Mankato expansion | New geography opened |
| #327 | Traditional DB exhaustion | See `pipeline-exhaustion-cycle327.md` |
| #318 | Creative/freelance + referral partners | New verticals opened |
| #312 | Nurse/medical deep dive | 7 fresh nurse leads |
| #277 | 1,000-lead milestone | Episcopal Diocese Chicago (6 staff), Glenn Memorial UMC |
| #274 | DB connection verified | ecosystem_central on localhost:5432 |
| #273 | Nurse vertical + dietitian/chiro vertical | First nurse (RN/NP/LPN) deployment; RD/chiro patterns |
| #271 | Church vertical + nurse vertical | First church staff deployment; 100% email-verified milestone |
| #270 | FL 57.3% penetration | 389 cities, 62/67 counties |
| #267 | DB source verified | people_unified.public.lead confirmed active |
| #232 | n8n Docker confirmed | K11, port 5678, health check passing |

## Vertical Status (as of #333)

- **Active:** mental health therapists, school staff, PT/fitness, massage therapy, yoga/pilates, chiropractic, RD/nutrition, wellness coaches
- **Depleted:** oliabo_leads (EXHAUSTED #318), real estate agents, pastors, nurses (DB queries too slow), insurance agents, small biz owners (non-fitness)

## Technical Notes

- **oliabo_leads schema:** uses `full_name` (single field), NOT `first_name`/`last_name`
- **oliabo_edina_leads schema:** DIFFERENT — no `search_keywords` or `location_*` columns
- **ecosystem_central:** on localhost (127.0.0.1), port 5432, `memory_writer` user
- **people_unified:** `primary_email` (NOT `email`), `city`/`state` (NOT `location`)
- **FL query:** No `county` column exists; deployed-city extraction via grep on leads-found.md
- **n8n:** Docker container on K11, port 5678
