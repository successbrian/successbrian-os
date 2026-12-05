# Health Scout — Aug 14 Run (Cron Session)

## Summary: 10 new leads | diabetes+data+visualization + wearable+sensor are 🔥 FRESH veins

### Run Context
- **Date:** Aug 14, 2026
- **Mode:** Cron job (no user present)
- **Method:** GitHub API — 55 calls within single rate-limit window
- **Raw leads:** 18 → **10 new + 10 emails** (after dedup)
- **8 leads filtered:** 7 already in DB, 1 Microsoft org (Sudip Mandal)

### Leads Inserted (10 new)

| # | Name | Email | Category | Repo |
|---|------|-------|----------|------|
| 1 | Jan Kechel | jan@kechel.de | omnipod pump | kechel/pumpfoil (1★) |
| 2 | Soumili Bhunia | soumilibhuniacs2002@gmail.com | diabetes viz | soumilibhuniacs2002-hub/Diabetes-ML (0★) |
| 3 | Mohammed Hisham | hishammuhammed085@gmail.com | diabetes viz | Hisham70900/Diabetes_Prediction (0★) |
| 4 | Palak Sachan | palakssachan@gmail.com | diabetes viz | palaksachan733/Data-Science-and-Visualization-lab-2 (0★) |
| 5 | Lucas Ancieta | infloopdev@gmail.com | wearable sensor | L-anc/BEAT (1★) |
| 6 | Andrea Leonardi | leoandrea14a@gmail.com | wearable sensor | Andrea-Leonardi/Multimodal_glicemic_analysis (0★) |
| 7 | Nadia Aimandi | nadia.aimandi@gmail.com | wearable sensor | naimandi/glucose-level-prediction (0★) |
| 8 | Rommel Bermudez | bermudez_homes@comcast.net | prediabetes p3 | rbermudezhomes-ai/prediabetes-predictive-model (1★) |
| 9 | Daniel Ellis Schwartz | daniel.ellis.schwartz@gmail.com | prediabetes p3 | delschwartz/Prediabetes_Health_Indicators (1★) |
| 10 | Vivaan Gupta | vgupta18@jh.edu | hypoglycemia p3 | VivaanGupta17/glucocast (1★) |

### Leads Filtered (8)

| Name | Email | Reason |
|------|-------|--------|
| Jaap Korthals Altes | jkaltes@hotmail.nl | Already in DB |
| Kin Lane | kinlane@gmail.com | Already in DB |
| Kin Lane | kin@apievangelist.com | Already in DB |
| Chris McGee | chris@tidepool.org | Already in DB |
| Kavindu Madulakshan | lkavindu199@gmail.com | Already in DB |
| SACHIN NAGARAJ | sachinnagaraj28@gmail.com | Already in DB |
| Sudip Mandal | sudipmandal@microsoft.com | Microsoft org + dupe email |
| Sudip Mandal | mailme.sudip.mandal@gmail.com | Microsoft org + dupe email |

### 1 Non-Health Repo Filtered

| Repo | Reason |
|------|--------|
| bondback-io/crypto-trading-bot | crypto keyword |
| govindagrawal822-commits/HealthInsight-Frontend | react/health-insight generic |

### Category Breakdown

| Category | Raw | New | Status |
|----------|-----|-----|--------|
| `diabetes+data+visualization` | 4 | 4 | 🔥 **HIGH** — 4/4 new! Brand-new vein. Page 2 untested. |
| `wearable+glucose+sensor` | 3 | 3 | 🔥 **HIGH** — 3/3 new! Brand-new vein. Page 2 untested. |
| `prediabetes+tracker+OR+app` (page 3) | 2 | 2 | **MEDIUM** — still yielding at page 3 depth |
| `hypoglycemia+alert+OR+detector` (page 3) | 1 | 1 | **MEDIUM** — thin at page 3, but still alive |
| `omnipod+OR+tandem+OR+medtronic+pump` | 1 | 1 | **MEDIUM** — 1 new, limited repos |
| `dexcom+clarity+OR+clinic` | 3 | 0 | ⛔ **DEPLETED** — only Jaap + Kin found, both DB |
| `libre+link+up+desktop` | 3 | 0 | ⛔ **DEPLETED** — Sudip=Microsoft, Kavindu=DB |
| `broad_interleaved` | 1 | 0 | ⛔ 1 dupe (SACHIN) |

### New Depletion Discoveries (Aug 14)

| Category | Reason |
|----------|--------|
| `dexcom+clarity+OR+clinic` | Only Jaap (Juggluco) + Kin Lane repos; both in DB |
| `libre+link+up+desktop` | Sudip=Mandalam=Microsoft org; Kavindu already in DB |

### Fresh Veins Discovered (Aug 14)

| Category | Yield | Recommendation |
|----------|-------|----------------|
| `diabetes+data+visualization` | 4/4 new | **Page 2 immediately.** Brand-new untapped vein. |
| `wearable+glucose+sensor` | 3/3 new | **Page 2 immediately.** Brand-new untapped vein. |

### DB State (post-run)
- Total health-scout people: **327** (was 317)
- Total health-scout emails: **251** (was 241)
- API calls this run: 55

### Next Run Recommendations
- `diabetes+data+visualization` (page 2) — page 1 yielded 4/4 new leads
- `wearable+glucose+sensor` (page 2) — page 1 yielded 3/3 new leads
- `prediabetes+tracker+OR+app` (page 4) — page 3 still yielded 2 new
- `glucose+prediction+model` — ML prediction repos (distinct from viz/sensor)
- `diabetes+dashboard+OR+analytics` — glucose analytics dashboards
- `glucose+forecast+OR+prediction` — time-series glucose prediction models
