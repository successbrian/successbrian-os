# Health Scout — Aug 13 Run (Cron Session)

## Summary: 6 new leads | Prediabetes page 2 still yielding | SGLT2/diabetes-coach/berberine all depleted

### Run Context
- **Date:** Aug 13, 2026
- **Mode:** Cron job (no user present)
- **Method:** GitHub API — 55 calls within single rate-limit window
- **Raw leads:** 13 → **6 new + 6 emails** (after dedup)
- **7 leads filtered:** 4 within-batch duplicates, 3 already in DB, 0 non-health caught by keyword filter
- **5 non-health repos filtered** by keyword filter

### Leads Inserted (6 new)

| # | Name | Email | Category | Repo |
|---|------|-------|----------|------|
| 1 | Andris Gauračs | andrisgauracs@gmail.com | glucose+monitor+diy | andrisgauracs/DIY-Glucose-Monitor (8★) |
| 2 | Benjamin Leopold | cometsong@gmail.com | prediabetes p2 | StanfordBioinformatics/hmp2lims (2★) |
| 3 | Denis Salins | salins.denis@gmail.com | prediabetes p2 | StanfordBioinformatics/hmp2lims (2★) |
| 4 | Raymond Ma | maraymond@yahoo.com | prediabetes p2 | rama1997/PrediabetesQuiz (1★) |
| 5 | Francesco Zaccardi | frazac@fastwebnet.it | prediabetes p2 | frazac82/Multistate_Prediabetes_Cancer (2★) |
| 6 | Ayomikun Adegoke | ayodaniel@iflux.app | hypoglycemia p2 | DebugHer/diabetes-hypoglycemia-forecast (1★) |

### Leads Filtered (7 + 2 non-health)

| Name | Email | Reason |
|------|-------|--------|
| Kin Lane | kinlane@gmail.com | Already in DB |
| Kin Lane | kin@apievangelist.com | Already in DB |
| Richard Sprague | richardsprague@gmail.com | Already in DB |
| Jaap Korthals Altes | jkaltes@hotmail.nl | Already in DB |
| Raymond Ma | raymondma44@gmail.com | Within-batch dupe (2nd email) |
| Gajula Finance Tracker | gajulaallinonefinancetracker@gmail.com | Non-health repo (finance tracker) |
| Serhii Zabolotnii | zabolotnii.serhii@csbc.edu.ua | Non-health repo (DSGE model) |

### Category Breakdown

| Category | Raw | New | Status |
|----------|-----|-----|--------|
| `insulin+pen+OR+needle+app` | 2 | 0 | ⛔ Kin Lane already in DB. Mostly non-health repos. |
| `glucose+monitor+diy` | 2 | 1 | **FRESH** — 1 new (Andris), 1 dupe (Richard). Limited repos. |
| `dexcom+share+OR+follow` | 1 | 0 | ⛔ Jaap already in DB. Core repos mined. |
| `SGLT2+OR+metformin+tracker` | 0 | 0 | ⛔ **DEPLETED** — all non-health |
| `diabetes+coach+OR+coaching+app` | 0 | 0 | ⛔ **DEPLETED** — all non-health |
| `berberine+OR+cinnamon+supplement` | 0 | 0 | ⛔ **DEPLETED** — non-health |
| `prediabetes+tracker+OR+app` (page 2) | 4 | 4 | 🔥 **HIGH** — 4/4 new leads. Page 3 untested. |
| `hypoglycemia+alert+OR+detector` (page 2) | 1 | 1 | **MEDIUM** — 1 new. Page 3 untested. |
| `insulin+pump+OR+pen+tools` (page 2) | 0 | 0 | ⛔ **SATURATED** |
| `diabetes+logging+OR+journal` (page 2) | 0 | 0 | ⛔ **SATURATED** |
| `nutrition+tracker+diabetes` (page 2) | 0 | 0 | ⛔ **SATURATED** |

### New Depletion Discoveries (Aug 13)

| Category | Reason |
|----------|--------|
| `SGLT2+OR+metformin+tracker` | All results were finance tracker repos |
| `diabetes+coach+OR+coaching+app` | All results were non-health repos |
| `berberine+OR+cinnamon+supplement` | Non-health repos (DSGE model) |
| `insulin+pump+OR+pen+tools` (page 2+) | Page 2 empty |
| `diabetes+logging+OR+journal` (page 2+) | Page 2 empty |
| `nutrition+tracker+diabetes` (page 2+) | Page 2 empty |

### DB State (post-run)
- Total health-scout people: **317** (was 311)
- Total health-scout emails: **241** (was ~235)
- API calls this run: 55

### Next Run Recommendations
- `prediabetes+tracker` (page 3) — page 2 yielded 4 new leads
- `hypoglycemia+alert+OR+detector` (page 3) — page 2 yielded 1 new lead
- `dexcom+clarity+OR+clinic` — Dexcom Clarity clinical portal (brand-new angle)
- `omnipod+OR+tandem+OR+medtronic+pump` — insulin pump brand-specific tools
- `diabetes+data+visualization` — glucose data viz dashboards
- `libre+link+up+desktop` — LibreLinkUp desktop tools (distinct from API)
- `wearable+glucose+sensor` — broader wearable sensing
