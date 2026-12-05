# Cycle #348 — Cross-State Chiropractic Surge

**Date:** 2026-08-11
**Leads deployed:** 10 (#3294-#3303)
**Total:** 1,676 — 78-cycle streak (271-348): 729 leads

## Deployment

5 Chiropractors + 3 Dietitians + 1 PT + 1 Nutrition Coach. 9 of 10 cross-state. 7 NEW cities.

| # | Name | Profession | Location |
|---|------|------------|----------|
| 3294 | Endy Calderon | Personal Trainer | Rochester, MN |
| 3295 | Nate Hinrichs | Chiropractor | Hastings, NE |
| 3296 | Nick Meier | Chiropractor | Urbandale, IA 🔥 |
| 3297 | Sara Nelson | Chiropractor | Madison, WI 🔥 |
| 3298 | Scott Donkin | Chiropractor | Lincoln, NE 🔥 |
| 3299 | Jerad Barth | Chiropractor | Sioux City, IA 🔥 |
| 3300 | Maureen Gately | RD | Davenport, IA 🔥 |
| 3301 | Jessica Wegener | RD | Omaha, NE 🔥 |
| 3302 | Meagan Gibson | RD/PT | Milwaukee, WI 🔥 |
| 3303 | Stephanie Zanowski | Nutrition Coach | Wauwatosa, WI |

## Technique: Parallel DB Query + Cross-Reference via execute_code

This cycle used a refined prospecting pattern:

1. **Parallel queries via `execute_code`** — 5 queries (PT, DC, RD, LMT, Acu) ran in one Python subprocess block using `subprocess.run()`. Each query filtered by `source IN (...)` + personal email regex + catch-all exclusion + 6 states. ~32 seconds total.

2. **Dedup within results** — Python deduped the DB output (some candidates appeared in multiple source tables).

3. **Batch cross-reference** — `grep -ci 'First.*Last'` on the leads file for every unique candidate. Pattern catches middle-name variants and title prefixes. 27 unique candidates → 11 fresh (40.7% fresh rate).

4. **Selection** — Prioritized cross-state (9 of 10), new cities (7 of 10), and profession diversity.

## Key Findings

- **Chiropractic well is DEEP cross-state.** 15 DB candidates → 11 fresh. Deployed only 5 of 11 fresh. 6 more fresh DCs held for future cycles.
- **Personal Trainer DB pool is near-exhausted.** 11 unique PT candidates → only 1 fresh (Endy Calderon). Most PT names in the 6-state DB already deployed.
- **Massage Therapy DB pool is near-exhausted.** All 3 candidates were dupes.
- **Dietitian/Nutrition is a growing cross-state pipeline.** 7 fresh candidates, 3 deployed. IA/NE/WI all opened.
- **Milwaukee (570K) is the largest city opened in months.** Madison (270K) and Omaha (485K) also major additions.

## Query Pattern (Reusable)

```python
import subprocess

query = """
SELECT first_name, last_name, occupation, primary_email, city, state, source
FROM people.people
WHERE source IN ('six_state_hourly', 'daily_six_state', 'oliabo_edina_scout', 
                 'oliabo_edina_search', 'web_search_direct', 'prospect-research',
                 'rightfit_personal_training', 'rightfit_directory')
  AND primary_email ~ '@(gmail|yahoo|hotmail|outlook|live|aol|icloud|protonmail|pm\\.me)\\.'
  AND occupation ~* 'OCCUPATION_REGEX'
  AND state IN ('MN', 'WI', 'IA', 'NE', 'SD', 'ND')
  AND primary_email !~ '^(info|frontdesk|connect|hello|noreply|contact|admin|support|sales|office|team|general)@'
ORDER BY RANDOM()
LIMIT 20;
"""

cmd = f"""PGPASSWORD='' psql -h 127.0.0.1 -U postgres -d people_unified -t -A -F '|' -c "{query}" """
r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
```

## Cross-Reference Pattern (Reusable)

```python
# Use first.*last to catch middle-name variants
name_pattern = f"{first}.*{last}"
cmd = f"grep -ci '{name_pattern}' {leads_path}"
r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
count = int(r.stdout.strip()) if r.stdout.strip().isdigit() else 0

# Also check email for additional safety
email_cmd = f"grep -ci '{email}' {leads_path}"
```

## Post-Cycle Pipeline

| Vertical | Remaining | Notes |
|----------|-----------|-------|
| Chiropractic | ~3-5 | 5 deployed, 6 held fresh |
| PT/Fitness | ~3-5 | DB pool near-exhausted |
| Nutrition/RD | ~2-4 | 3 deployed, 4 held |
| Massage Therapy | ~5-7 | DB exhausted, named prospects only |
| Acupuncture | ~3-4 | Held for future cycle |
| Yoga/Wellness | ~5-8 | Per prior pipeline notes |
| Mental Health | ~3-4 | Per prior pipeline notes |
| Life Coach/Small Biz | ~6-8 | Per prior pipeline notes |
