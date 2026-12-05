# Health Scout — Aug 8 Run (Cron Session)

## Summary: 5 new leads | glucose+prediction+model is 🔥 FRESH vein

### Run Context
- **Date:** Aug 8, 2026
- **Mode:** Cron job (no user present)
- **Method:** GitHub API — 61 calls
- **Raw leads:** 16 → **5 new people, 6 new emails** (after dedup)
- **10 leads filtered:** 9 already in DB, 1 non-health (car-costs)
- **Categories tested:** diabetes+data+visualization, wearable+glucose+sensor, glucose+prediction+model, diabetes+dashboard, glucose+forecast, omnipod pump brands, prediabetes p2-3, hypoglycemia p2-3

### Leads Inserted (5 people, 6 emails)

| # | Name | Email | Category | Repo |
|---|------|-------|----------|------|
| 1 | Arpit Jha | arpit.jha0307@gmail.com | glucose+prediction+model | arj87/DBPS (0★) |
| 2 | Pulak Saha | saha.pa85@gmail.com + pulak2164@gmail.com | glucose+prediction+model | Pulak-PSR/CGMacros (0★) |
| 3 | Ravish Jha | ravishjha514@gmail.com | glucose+prediction+model | Ravishjha-ctrl/Diabetes-prediction-model (0★) |
| 4 | Varsha V Nayak | varshavnayak2003@gmail.com | diabetes+dashboard | VarshaNayak18/medical-disease-prediction (0★) |
| 5 | Shaun Benetti | shaun.benetti@gmail.com | glucose+forecast | shaunbenetti/Health-Historian (0★) |

### Leads Filtered (10)

| Name | Email | Reason |
|------|-------|--------|
| Chris McGee | chris@tidepool.org | Already in DB |
| Mohammed Hisham | hishammuhammed085@gmail.com | Already in DB |
| Palak Sachan | palakssachan@gmail.com | Already in DB |
| Soumili Bhunia | soumilibhuniacs2002@gmail.com | Already in DB |
| Kin Lane | kinlane@gmail.com | Already in DB |
| Kin Lane | kin@apievangelist.com | Already in DB |
| Nadia Aimandi | nadia.aimandi@gmail.com | Already in DB |
| Lucas Ancieta | infloopdev@gmail.com | Already in DB |
| Andrea Leonardi | leoandrea14a@gmail.com | Already in DB |
| Colm Finn | colfin22@gmail.com | NON-HEALTH: colfin22/car-costs (car costs app, not health) |

### Category Breakdown

| Category | Raw | New | Status |
|----------|-----|-----|--------|
| `glucose+prediction+model` | 5 | 4 | 🔥 **HIGH** — 4/5 new (1 dupe). Brand-new vein. Page 2 untested. |
| `glucose+forecast+OR+prediction` | 1 | 1 | **MEDIUM** — 1 new. Page 2 untested. |
| `diabetes+dashboard+OR+analytics` | 1 | 1 | **MEDIUM** — 1 new. Page 2 untested. |
| `diabetes+data+visualization` | 4 | 0 | ⛔ **SATURATED** — All 4 already in DB |
| `wearable+glucose+sensor` | 5 | 0 | ⛔ **SATURATED** — All 5 already in DB |
| `omnipod+OR+tandem+OR+medtronic+pump` | 1 | 0 | ⛔ 1 non-health (car-costs) |

### New Depletion Discoveries (Aug 8)

| Category | Reason |
|----------|--------|
| `diabetes+data+visualization` | All 4 leads already in DB from prior runs |
| `wearable+glucose+sensor` | All 5 leads already in DB from prior runs; Kin Lane and others pre-mined |

### New False Positive to Filter

| Keyword | Reason |
|---------|--------|
| `car` | colfin22/car-costs matched omnipod pump search via unrelated substring |

### DB State (post-run)
- Total health-scout people: **336** (was 331)
- Total health-scout emails: **260** (was 254)
- API calls this run: 61

### Next Run Recommendations
- `glucose+prediction+model` (page 2) — page 1 yielded 4/5 new leads
- `glucose+forecast+OR+prediction` (page 2) — page 1 yielded 1 new
- `diabetes+dashboard+OR+analytics` (page 2) — page 1 yielded 1 new
- `blood+sugar+prediction` — ML prediction angle (distinct from glucose+prediction)
- `cgm+prediction+model` — CGM-specific prediction models
- `diabetes+risk+prediction` — disease risk prediction models (distinct from glucose prediction)
