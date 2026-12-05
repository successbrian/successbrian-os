# Curated Diabetes/CGM GitHub Repos — Viable Lead Source (Sep 19 2026)

## Context
Pitfall #20 in the main SKILL.md states GitHub health-topic commit search yields almost zero personal emails (verified Sep 17). However, **curated specific repos in the diabetes/CGM ecosystem ARE viable**.

## Sep 19 2026 Results
Querying these 10 curated repos produced **3 verified leads** (10 commits checked, ~30% yield):

| Repo | Lead | Email |
|------|------|-------|
| openaps/openaps | Eugene Girard | eugene.girard@gmail.com |
| LoopKit/Loop | Pete Schwamb | pete@schwamb.net |
| LoopKit/Loop | Eric Jensen | elnjensen@gmail.com |

## Key Distinction
- **Broad API keyword searches** (`"ozempic" OR "semaglutide" in:description`): DEAD — all noreply GitHub emails (Pitfall #20)
- **Curated specific repos** (OpenAPS, LoopKit/Loop, Nightscout, Tidepool): VIABLE — developers on these projects are real people with public commit emails

## Recommended Repo List for Health-Scout GitHub Mining
```python
HEALTH_REPOS = [
    "openaps/openaps",           # OpenAPS - diabetes closed loop
    "LoopKit/Loop",              # Loop glucose management
    "nightscout/cgm-remote-monitor",  # Nightscout CGM
    "bgywn/Type1Diabetes",       # Type 1 diabetes tools
    "dextre/Type1Diabetes",      # diabetes tools
]
```

## Method
1. For each repo, fetch 3-5 recent commits via `https://api.github.com/repos/{repo}/commits?per_page=5`
2. Extract `commit.author.name` + `commit.author.email`
3. Filter noreply/.local/SaaS emails (same as standard health-scout)
4. Check name↔email alignment (email local part should contain part of name)
5. Insert via 3-step psql pattern (NOT DO-blocks — they silently fail in cron)

## Rate Limits
- Unauthenticated: ~60 req/hr, consumed in ~20 API calls
- Space commits 3-5s apart
- If 403 received, stop — fresh terms will work next run
