# Health Scout — Aug 8 Run v3 (Cron Session)

## Summary: 5 new leads | T1D/HbA1c fully saturated | 4 new fresh veins

### Run Context
- **Date:** Aug 8, 2026 (v3 — third run on Aug 8)
- **Mode:** Cron job (no user present)
- **Method:** GitHub API — 78 calls total across 3 batches
- **Raw leads:** 17 → **5 new people, 5 new emails** (after dedup)
- **12 leads filtered:** 11 dupes, 1 bot (action@github.com)
- **Fresh angles tested:** 13 new GitHub topics

### Leads Inserted (5 people, 5 emails)

| # | Name | Email | Category | Repo |
|---|------|-------|----------|------|
| 1 | Ivar Hammerset | ivar.hammerset@ignite.no | freestyle+libre+3+app | Hammerset/sugarbar (1★) |
| 2 | Didar Murad | didarmurad2019@gmail.com | AID+automated+insulin+delivery | didarmurad2019/Package_IntelligentAID (0★) |
| 3 | Pedro Gonzalez | plgonzalez@me.com | glucose+data+export+tool | plgonzalezrx8/stelo_extractor (0★) |
| 4 | Rudra Pratap Singh | rrudrapratap447@gmail.com | blood+glucose+ml+predict | rrudrapratap447-creator/Diabetes-Predictor-With-ML (0★) |
| 5 | Easy Famliy (Lars) | lofrola@outlook.com | freestyle+libre+3+app | EasyLars/Libre3Bridge (2★) |

### Leads Filtered (12)

| Name | Email | Reason |
|------|-------|--------|
| Parul Kudtarkar | parulbioinf@gmail.com | Already in DB (T1D+predict p1 dupe) |
| Jaderic Dawson | jadericdawson@gmail.com | Already in DB (T1D+predict p1 dupe) |
| Jeff Zhou | aguang1202@gmail.com | Already in DB (T1D+predict p1 dupe) |
| Jeff Jaureguy | jeffpjaureguy@yahoo.com | Already in DB (T1D+predict p1 dupe) |
| Ayesha Parveen | parveenayesha1109@gmail.com | Already in DB (T1D+predict p1 dupe) |
| Caleb Bucci | booch2nd@gmail.com | Already in DB (HbA1c+predict p1 dupe) |
| Harish Gupta | guptaharish1230@gmail.com | Already in DB (HbA1c+predict p1 dupe) |
| Joris Beringer | jorisberinger@gmail.com | Already in DB (T1D+predict p2 dupe) |
| Paula de Blas Rioja | pdeblasrioj@alumni.unav.es | Already in DB (T1D+predict p2 dupe) |
| Yifei Jiang | jiangyifei2018@gmail.com | Already in DB (T1D+predict p2 dupe) |
| Sanjita Rawal | sanz.ra124@gmail.com | Already in DB (HbA1c+predict p2 dupe) |
| GitHub Action | action@github.com | BOT — GitHub Actions workflow commit |
| Kin Lane | kinlane@gmail.com | Already in DB (appears on 3 fresh queries) |
| Kin Lane | kin@apievangelist.com | Already in DB |
| Richard Sprague | richardsprague@gmail.com | Already in DB |
| Kavindu Madulakshan | lkavindu199@gmail.com | Already in DB |
| Amber Raizel Keller | raizel122006@gmail.com | Already in DB |

### Category Breakdown

| Category | Raw | New | Status |
|----------|-----|-----|--------|
| `freestyle+libre+3+app` | 2 | 2 | 🔥 **HIGH** — 2/2 new. Libre 3 BLE community. Page 2 untested. |
| `AID+automated+insulin+delivery` | 1 | 1 | **MEDIUM** — 1/1 new. Page 2 untested. |
| `glucose+data+export+tool` | 1 | 1 | **MEDIUM** — 1/1 new. Stelo = Dexcom's new OTC CGM. Page 2 untested. |
| `blood+glucose+ml+predict` | 1 | 1 | **MEDIUM** — 1/1 new. Page 2 untested. |
| `T1D+prediction` (pages 1-2) | 8 | 0 | ⛔ **FULLY SATURATED** — 8 dupes across both pages |
| `HbA1c+prediction` (pages 1-2) | 3 | 0 | ⛔ **FULLY SATURATED** — 3 dupes across both pages |
| `glucose+ketone+monitor` | 2 | 0 | ⛔ Kin Lane only (depleted) |
| `diabetes+telehealth+OR+telemedicine` | 1 | 0 | ⛔ Amber Raizel Keller dupe (depleted) |
| `metabolic+health+coach+app` | 2 | 0 | ⛔ Kin Lane only (depleted) |
| `continuous+glucose+monitor+diy` | 1 | 0 | ⛔ Richard Sprague dupe (depleted) |
| `dexcom+G7+app+hack` | 0 | 0 | ⛔ **DEPLETED** — zero repos |
| `diabetes+reversal+program+app` | 0 | 0 | ⛔ **DEPLETED** — zero repos |
| `libre+link+up+desktop` | 2 | 0 | ⛔ Kavindu dupe + GitHub Action bot (saturated) |

### New Depletion Discoveries

| Category | Reason |
|----------|--------|
| `T1D+prediction` (pages 1-2) | All 8 leads across both pages now in DB |
| `HbA1c+prediction` (pages 1-2) | All 3 leads across both pages now in DB |
| `diabetes+telehealth+OR+telemedicine` | 1 lead, dupe |
| `metabolic+health+coach+app` | Kin Lane only |
| `glucose+ketone+monitor` | Kin Lane only |
| `continuous+glucose+monitor+diy` | Richard Sprague only |
| `dexcom+G7+app+hack` | Zero repos |
| `diabetes+reversal+program+app` | Zero repos |

### New Bot Email Discovered

| Email | Source | Fix |
|-------|--------|-----|
| `action@github.com` | GitHub Actions workflow commit in lkavindu199/LibreLinkUpDesktop_dev_new | Added to BAD_EMAIL_PATTERNS |

### Web Search Attempts

6 web search queries attempted — all returned generic medical sites or zero results. GitHub remains the ONLY viable source.

### DB State (post-run)
- Total health-scout people: **378** (was 373)
- Total health-scout emails: **302** (was 297)
- API calls this run: 78

### Next Run Recommendations
- `freestyle+libre+3+app` (page 2) — page 1 was 2/2 new
- `AID+automated+insulin+delivery` (page 2) — page 1 was 1/1 new
- `glucose+data+export+tool` (page 2) — page 1 was 1/1 new
- `blood+glucose+ml+predict` (page 2) — page 1 was 1/1 new
- `dexcom+stelo+app` — Stelo is Dexcom's new OTC CGM (not yet searched)
- `libre+3+direct+bluetooth` — Libre 3 BLE direct communication (not yet searched)
- `glucose+apple+watch+app` — Apple Watch glucose integration (not yet searched)
- `diabetes+community+platform` — community/social platforms for diabetics (not yet searched)
