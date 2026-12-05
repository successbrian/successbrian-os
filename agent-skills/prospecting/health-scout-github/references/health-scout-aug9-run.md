# Health Scout — Aug 9 Run (Cron Session)

## Summary: 19 new leads from GitHub | Nightscout/Tidepool/xDrip communities opened

### Run Context
- **Date:** Aug 9, 2026
- **Mode:** Cron job (no user present)
- **Method:** GitHub API — 7 category searches → 51 repos → all commits fetched → 23 raw leads → 19 new
- **Prior run saturation:** Aug 8 exhausted inflammation + GLP-1 + page 1 of CGM/metabolic

### Leads Inserted (19 new, 4 duplicates filtered)

| # | Name | Email | Category | Repo |
|---|------|-------|----------|------|
| 1 | Ben West | bewest@gmail.com | Nightscout | nightscout/cgm-remote-monitor (2,799★) |
| 2 | Scott Hanselman | scott@hanselman.com | Nightscout | shanselman/nightscout-cgm-skill (57★) |
| 3 | Sascha Scandella | sascha.scandella@gmail.com | Nightscout | SpikeApp/Spike (320★) |
| 4 | Timo Schlueter | timo.schlueter@me.com | Nightscout | timoschlueter/nightscout-librelink-up (289★) |
| 5 | Howard Look | howard@tidepool.org | Tidepool | tidepool-org/urchin-android (3★) |
| 6 | Nicolas Hery | hery.nicolas@gmail.com | Tidepool | tidepool-org/in-d-gestion (5★) |
| 7 | Frederik Wagner | typ1.diafreddy@gmail.com | xDrip | FreDiabetics/xDrip-Tasker-Tizen-Watchface (58★) |
| 8 | Cian Gallagher | cian.gallagher@zendesk.com | xDrip | Cian911/tmux-xdrip (13★) |
| 9 | Flavia Giammarino | flavia.giammarino@gmail.com | CGM pg2 | flaviagiammarino/stanford-hypoglycemia-forecasting (8★) |
| 10 | Vita Midori | hi@vitamidori.com | CGM pg2 | vitawasalreadytaken/glucoscape (10★) |
| 11 | Richard Sprague | richardsprague@gmail.com | CGM pg2 | richardsprague/cgm (9★) |
| 12 | Shomrat Amin | shomrattm@gmail.com | CGM pg2 | shomratamin/noninvasive-glucose-meter-ML (8★) |
| 13 | Eric Cooper | ecc@cmu.edu | CGM pg2 | ecc1/dexcom (10★) |
| 14 | Naman Gaonkar | namanrgaonkar@gmail.com | BloodSugar pg2 | NamanGaonkar/ViteMate.V1 (3★) |
| 15 | Raktim Mondal | raktimmondal956@gmail.com | BloodSugar pg2 | Raktim-2003/Life-logix (4★) |
| 16 | Shahiru Edirisinghe | shahiru.edirisinghe@gmail.com | BloodSugar pg2 | funky-dev99/Blood-Sugar (3★) |
| 17 | Harris Baskaran | harrispeter@gmail.com | BloodSugar pg2 | harry2040/jawbone (3★) |
| 18 | Muhammad Dimas Adijanto | adijanto.205026@mhs.its.ac.id | Metabolic pg3 | dmsadjt/crud-screening-metabolic (0★) |
| 19 | Fady Mondy | info@3x1.io | Metabolic pg3 | fadymondy/health-debug (0★) |

### Duplicates Filtered (4 of 23 raw leads already in DB)
- Chris McGee (chris@tidepool.org), Gerrit Niezen (gerrit@tidepool.org), Todd Kazakov (todd.kazakov@gmail.com), Tom White (tom.e.white@gmail.com) — all from prior Tidepool harvest runs

### Category Breakdown
| Category | Repos Found | New Leads | Status |
|----------|------------|-----------|--------|
| Nightscout+CGM | 8 | 4 | **FRESH** — first harvest of this community |
| Tidepool+diabetes | 8→6 new | 2 | **FRESH** — 2 Tidepool org members already in DB |
| xDrip+glucose | 8 | 2 | **YIELDING** — limited total repos |
| DIY looping+insulin | 3 | 0 | **DEPLETED** — all pre-mined |
| CGM page 2 | 8 | 5 | **YIELDING** — page 3 worth trying |
| Blood Sugar page 2 | 8→5 filtered | 4 | **THIN** — 3 non-health repos caught by filter |
| Metabolic page 3 | 8→6 filtered | 2 | **LOW YIELD** — mostly non-health at this depth |

### Non-Health Repos Caught by Filter (7 total)
- Maerkert/Maja---Blood-sugar-monitoring-system, Davidosky007/tracking-app-react, NicolaDean/Insulink
- mohammadkhalaf262002-blip/bmi-health-calculator, Rajapurkarhm/sattva-health-app (409 error), saraxatunhacizade-maker/HealthTrack

### Notable Prospects
- **Ben West** — Creator of Nightscout (2,799★), the flagship open-source CGM remote monitoring project
- **Scott Hanselman** — Microsoft VP of Developer Community, built Nightscout Alexa skill
- **Howard Look** — Founder/CEO of Tidepool (nonprofit diabetes data platform)
- **Richard Sprague** — Quantified-self pioneer, personal CGM data analysis
- **Eric Cooper** — CMU researcher, Dexcom CGM data tools

### Harvest Script Improvements (Aug 9)
- **Non-health repo filtering** — Added 20+ keyword bank covering IT asset mgmt, CSS/JS frameworks, crypto, DevOps, generic wrappers
- **Category interleaving** — `random.shuffle(repos)` within each category for broad coverage
- **`.local` TLD filtering** — macOS hostname emails filtered alongside noreply.github.com
- **Parenthetical stripping** — `name.split("(")[0].strip()` for `Name (via Bot)` patterns
- **Non-health skip logging** — each filtered repo logged to stderr for audit trail

### DB State (post-run)
- Total health-scout people: 268 (was 214 after Aug 8)
- Total health-scout emails: 188 (was ~133 after Aug 8)
- New IDs: 234971896–234971914

### Next Run Recommendations
- **LoopKit/FreeAPS/iAPS** — DIY closed-loop insulin delivery forks (untapped community)
- **Dexcom/Libre API wrappers** — CGM hardware bridge repos by individual devs
- **CGM page 3** — still ~9K repos; page 2 yielded 5 leads
- **AID systems** — `"AID" OR "closed loop" insulin pump` — automated insulin delivery
- **Nightscout plugins** — `"Nightscout" plugin OR bridge OR uploader` — plugin ecosystem beyond core repo
- **Skip: inflammation, GLP-1, DIY looping, metabolic pages 3+** — fully depleted
