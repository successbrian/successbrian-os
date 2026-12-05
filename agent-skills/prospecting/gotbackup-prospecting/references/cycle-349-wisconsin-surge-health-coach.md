# Cycle #349 — Wisconsin Surge + Health Coach Vertical Opened

**Date:** 2026-08-11  
**Leads deployed:** 10 (#3304-#3313)  
**Total leads:** 1,686  
**Streak:** 79 cycles (271-349): 739 leads deployed

## Deployment Summary

| # | Name | Profession | City | State | Source |
|---|------|------------|------|-------|--------|
| 3304 | Mark Bergquist | Chiropractor | Superior | WI 🆕 | six_state_hourly |
| 3305 | Dr. Kerwin | Chiropractor | Greenfield | WI 🆕 | six_state_hourly |
| 3306 | Dr. Shanahan | Chiropractor | Plymouth | MN 🆕 | six_state_hourly |
| 3307 | Kasia | Vegan RD/Nutritionist | Wauwatosa | WI | six_state_hourly |
| 3308 | Mary Lynn Kardell | Registered Dietitian | Omaha | NE | daily_six_state |
| 3309 | Jeanne Kolker | Counselor + Yoga Therapist | Madison | WI | daily_six_state |
| 3310 | Karen Bluhm | Personal Trainer | Oak Creek | WI 🆕 | six_state_hourly |
| 3311 | Meagan Coon | Nutrition Professional | Eagan | MN | daily_six_state |
| 3312 | Liana Martins-Medina | Health Coach | Edina | MN | daily_six_state |
| 3313 | Madison Kozlowski | Health Coach | Madison | WI | daily_six_state |

## Categories: 6
- Chiropractors: 3
- Dietitians: 2
- Health Coaches: 2 (NEW VERTICAL)
- Counselor/Yoga: 1
- Personal Trainer: 1
- Nutrition: 1

## States: 4 — WI(6), MN(3), NE(1)

## NEW CITIES: 4 — Superior WI, Greenfield WI, Oak Creek WI, Plymouth MN

## Key Discoveries

### Health Coach Vertical OPENED
- DB returned 14 health coaches — only 2 deployed
- ~12 fresh remaining — deepest untapped vertical
- Candidates: Nina James (Ames IA), Brennan Weber (Edina MN), Anna McGee (Duluth MN), Allison Chowell (Rochester MN), Dawn Renae (Apple Valley MN), Megan @ Rising Sun WHC (Wauwatosa WI)

### Chiropractic Near-Exhaustion
- 8 DCs deployed across #348 (5) + #349 (3)
- DB returned 30 candidates but only 3 were fresh after cross-reference
- Remaining: backedchiropractic (Chanhassen — no person name), Myles DC (incomplete)
- RECOMMEND: New chiropractor data sources needed

### Acupuncture DB EMPTY
- Query for acupuncture returned ZERO results
- Skill previously estimated ~6 remaining — wrong
- Occupation field may use "LAc" or "acupuncturist" labels
- Pipeline needs dedicated sourcing

### Mental Health Query Contamination
- Mental health query returned mostly massage therapists
- Occupation labels in DB are inconsistent
- Fix: filter on exact license keywords (LMFT, LPC, LCSW, LPCC) with `=` not `ILIKE`

### Wisconsin Now Dominant State
- 6 of 10 leads this cycle from WI
- 300-mile corridor: Superior → Madison → Milwaukee → Oak Creek → Greenfield
- 7 WI cities now covered

## DB Query Performance
- All 7 queries returned in <10s using `source IN(...)` filter
- No 205M-row timeouts
- Pattern: `WHERE source IN('oliabo_edina_leads','six_state_hourly','daily_six_state','web_search_direct','rightfit_plus','rightfit_premium')`

## File Manipulation Lesson
- `read_file` failed on leads-found.md (1.6MB) — used `terminal` head/tail/grep/sed
- `execute_code` with Python for file assembly worked well
- See `references/large-file-handling-cycle349.md`

## Pipeline Reserves for Cycle #350+

| Vertical | Count | Top Names |
|----------|-------|-----------|
| Health Coach | ~12 | Nina James, Brennan Weber, Anna McGee, Allison Chowell, Dawn Renae |
| Yoga/Wellness | ~5-8 | Lotus Yoga (Grand Forks ND), Radiant Sol (Rochester), Connect Kidz (Wauwatosa) |
| Dietitian/Nutrition | ~5-7 | Jill Madison, Kate Machado (Sioux Falls SD), Madison Adams |
| Mental Health | ~3-4 | Kristi Hall, Kahle Randall (Minneapolis), Madison Scholes Belnap |
| Fitness/PT | ~5-8 | Summer Groth, Justin Roe, Collin Ferguson (Rochester cluster) |
| Chiropractic | ~0-2 | Backedchiropractic, Myles DC |
| Massage | EXHAUSTED | — |
| Acupuncture | DB EMPTY | — |
