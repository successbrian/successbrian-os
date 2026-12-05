# Health Scout — Aug 12 Run (Cron Session)

## Summary: 21 new leads | Prediabetes/hypoglycemia/insulin-pump are new fresh veins | Page-2 depths fully saturated

### Run Context
- **Date:** Aug 12, 2026
- **Mode:** Cron job (no user present)
- **Method:** GitHub API — 56 calls within single rate-limit window
- **Raw leads:** 22 → **21 new + 22 emails** (1 within-batch dupe: Pravin Carvalho, 2 emails)
- **19 duplicates caught** by pre-query dedup (existing email filter)
- **11 non-health repos filtered**

### Leads Inserted (21 new, 1 within-batch dupe)

| # | Name | Email | Category | Repo |
|---|------|-------|----------|------|
| 1 | Maria Tawfek | mariatawfek388@gmail.com | prediabetes | Amir-Moris/Diabetes-Health-Indicators |
| 2 | Paul Gagniuc | paul_gagniuc@acad.ro | prediabetes | Gagniuc/Diabetes-prediction-2.0 |
| 3 | Taynara Formagini | taynaraformagini@gmail.com | prediabetes | taynaraformagini/NHANESDPP |
| 4 | Tracy Cardwell | tracy.a.cardwell@gmail.com | prediabetes | tcardwell/Diabetes-Study |
| 5 | Mostafa Ramezani | crystalsoft2010@gmail.com | hypoglycemia | fanoos/heart_rate_monitor |
| 6 | Mu-Ruei Tseng | morris88826@gmail.com | hypoglycemia | PSI-TAMU/D1NAMO |
| 7 | Simon Föll | sfoell@ethz.ch | hypoglycemia | im-ethz/radar |
| 8 | Pravin Carvalho | pcarvalho@sunriselabs.com + pravincar@gmail.com | insulin pump | erichilarysmithsr/insulinprotocol |
| 9 | Pete Schwamb | pschwamb@gmail.com | insulin pump | LoopKit/LoopKit |
| 10 | Cameron Ingham | camji555@gmail.com | insulin pump | LoopKit/LoopKit |
| 11 | Artiom Kenibasov | artiom@gmail.com | CGM/Nightscout | ktomy/nightscout-clock |
| 12 | Chris McConnell | chris@humaine.studio | CGM/Nightscout | ktomy/nightscout-clock |
| 13 | Kavindu Madulakshan | lkavindu199@gmail.com | CGM/LibreLinkUp | Crazy-Marvin/LibreLinkUpDesktop |
| 14 | Diego Pettenò | flameeyes@flameeyes.com | glucometer | glucometers-tech/glucometerutils |
| 15 | Benjamin Kerensa | bkerensa@gmail.com | diabetes app | Glucosio/glucosio-android |
| 16 | Chris Walters | walters@id.com | diabetes app | Glucosio/glucosio-android |
| 17 | Paolo Rotolo | paolorotolo@ubuntu.com | diabetes app | Glucosio/glucosio-android |
| 18 | Jinyu Xie | xjygr08@gmail.com | diabetes sim | jxx123/simglucose |
| 19 | Stephen Murphy | smurphy54321@gmail.com | diabetes log | murphy1/DiabDaily |
| 20 | Alex Chaplianka | alexettelis@gmail.com | nutrition | airmed-dev/meals |
| 21 | Yaroslav Sorochan | yaroslavsorocan89@gmail.com | nutrition | soroqn1/foodshot-docs |

### Category Breakdown

| Category | Raw | New | Status |
|----------|-----|-----|--------|
| `prediabetes+tracker+OR+app` | 4 | 4 | 🔥 **FRESH** — first harvest, all new |
| `hypoglycemia+alert+OR+detector` | 3 | 3 | 🔥 **FRESH** — first harvest, all new |
| `insulin+pump+OR+pen+tools` | 4 | 3 | 🔥 **FRESH** — LoopKit + misc; 1 dupe (Pravin, 2nd email) |
| `berberine+OR+cinnamon+blood+sugar` | 3 | 3 | Mixed — search matched CGM repos (Nightscout/Libre), not berberine. Valid health leads, correctly tagged CGM. |
| `diabetes+logging+OR+journal` | 5 | 5 | 🔥 Glucosio (428★) + glucometerutils + simglucose |
| `nutrition+tracker+diabetes` | 3 | 3 | YIELDING — DiabDaily + meal trackers |
| `fasting+glucose+tracker` | 0 | 0 | ⛔ **DEPLETED** — all non-health repos |
| `carb+counting+app` | 0 | 0 | ⛔ **DEPLETED** — all non-health repos |
| `A1C+tracker` (page 2) | 0 | 0 | ⛔ **SATURATED** — page 2 empty |
| `glycemic+index` (page 2) | 0 | 0 | ⛔ **SATURATED** — page 2 empty |
| `type1+diabetes` (page 2) | 0 | 0 | ⛔ **SATURATED** — page 2 empty |
| `insulin+dose+calculator` (page 2) | 0 | 0 | ⛔ **SATURATED** — page 2 empty |

### New Depletion Discoveries

| Category | Reason |
|----------|--------|
| `fasting+glucose+tracker` | All results were generic fasting trackers (intermittent fasting apps), not glucose-related |
| `carb+counting+app` | All results were generic calorie counters, not diabetes-focused |
| `A1C+tracker` (page 2+) | Page 1 yielded Peter Shanks (Aug 11); page 2 empty |
| `glycemic+index` (page 2+) | Pages 1 yielded Maharin + Nassos (Aug 11); page 2 empty |
| `type1+diabetes` (page 2+) | Pages 1 yielded Seth + Régis (Aug 11); page 2 empty |
| `insulin+dose+calculator` (page 2+) | Pages 1 yielded Unal + Mohammed (Aug 11); page 2 empty |

### Berberine/Cinnamon Search Anomaly
The search `berberine+OR+cinnamon+blood+sugar` matched CGM repos (Nightscout clock, LibreLinkUp Desktop) via the `blood+sugar` substring — not because they had anything to do with berberine. This is a **false-positive search match** but the repos/people are **valid health leads** correctly tagged as CGM. Pattern: broad terms like `blood+sugar` will match ALL CGM/diabetes repos regardless of the specific herb/supplement term used alongside them.

### DB State (post-run)
- Total health-scout people: **311** (was 290 after Aug 11)
- Total health-scout emails: **235** (was ~213)
- API calls this run: 56 (within single rate-limit window)

### Next Run Recommendations
- `insulin+pen+OR+needle+app` — insulin delivery hardware (distinct from pumps)
- `glucose+monitor+diy` — DIY glucose monitoring projects
- `dexcom+share+OR+follow` — Dexcom share/follow communities (distinct from API bridges, which are saturated)
- `SGLT2+OR+metformin+tracker` — medication-specific tracking tools
- `diabetes+coach+OR+coaching+app` — diabetes coaching platforms
- **Skip permanently:** fasting+glucose, carb+counting, all page-2 depths (A1C, glycemic, type1, insulin-dose)
