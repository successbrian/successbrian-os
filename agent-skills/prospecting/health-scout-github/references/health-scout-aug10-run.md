# Health Scout — Aug 10 Run (Cron Session)

## Summary: 10 new leads | Libre+glucose+API is the new high-yield vein

### Run Context
- **Date:** Aug 10, 2026
- **Mode:** Cron job (no user present)
- **Method:** GitHub API — 11 topic searches + page-depth scanning using Aug 9 recommendations
- **API calls:** 62 (near 60/hr limit — consider authenticated requests for larger harvests)
- **Raw leads:** 20 → **10 new + 11 emails** (+1 alt email for Gerrit Niezen)

### Leads Inserted (10 new, 10 dupes filtered)

| # | Name | Email | Category | Repo |
|---|------|-------|----------|------|
| 1 | Nicolas Raverdy | nicolas.raverdy@hotmail.com | Nightscout+CGM | domien-f/carelink-bridge (20★) |
| 2 | Kin Lane | kinlane@gmail.com | cgm+glucose | api-evangelist/signos |
| 3 | Josh Friedman | friedman.josh03@gmail.com | xdrip+glucose | Jwiggiff/xDrip-Plugin-for-Smartspacer |
| 4 | Rafael Assis | ra-bonfim@hotmail.com | xdrip+glucose | RafaelBomfim128/GlucoseTaskbar (1★) |
| 5 | PARK YONGHO | dydgh233@yongcompany.co.kr | LoopKit+FreeAPS | dydgh233/soso-scaffold |
| 6 | **Jaap Korthals Altes** | jkaltes@hotmail.nl | Dexcom+API | **j-kaltes/Juggluco (431★)** |
| 7 | Oleh Liubchenko | dev@liubquanti.click | Libre+glucose+API | liubquanti/Libre-Link-Up-Tray (2★) |
| 8 | Haseeb Heaven | haseeb_heaven@yahoo.com | Libre+glucose+API | haseeb-heaven/glucose-gpt (5★) |
| 9 | Ryan Gregg | github@ryangregg.com | Libre+glucose+API | rgregg/libre-influx |
| 10 | **Rob Berwick** | rob.berwick@gmail.com | Libre+glucose+API | **robberwick/pylibrelinkup (33★)** |

**+1 alt email:** Gerrit Niezen — `me@gerritniezen.com` added to existing record (gerrit@tidepool.org already in DB).

### Duplicates Filtered (10 of 20 raw leads)
- Gerrit Niezen x2 (gerrit@tidepool.org, existing; me@gerritniezen.com, new — added as alt email)
- Chris McGee (chris@tidepool.org), Darin Krauss (darin.krauss@tidepool.org), Todd Kazakov (todd.kazakov@gmail.com)
- Cian Gallagher (cian.gallagher@zendesk.com), David Mosiah (mosiahdavid@gmail.com)
- Rafael Bomfim (ra-bonfim@hotmail.com — same email as Rafael Assis, different commit name)
- Unity Source Code (unitysourcecode2026@gmail.com — company bot, manually filtered)

### Category Breakdown

| Category | Repos | Raw | New | Status |
|----------|-------|-----|-----|--------|
| **Libre+glucose+API** | 8 | 4 | **4** | 🔥 **FRESH** — 100% hit rate, untapped vein |
| **Dexcom+API+bridge** | 8 | 2 | 1 | YIELDING — Juggluco (431★) is major find |
| **xdrip+glucose** | 8 | 3 | 2 | YIELDING — 1 dupe |
| **Nightscout+CGM** | 8 | 1 | 1 | ~Saturated — core repo contributors already mined |
| **cgm+continuous+glucose** | 8 | 1 | 1 | Page 1 saturated |
| **LoopKit+FreeAPS+iAPS** | 8 | 2 | 1 | Niche — 1 non-person (company account) filtered |
| **Tidepool+diabetes** | 8 | 5 | **0** | ⛔ **FULLY SATURATED** — all 5 dupes, Tidepool org fully mined |
| blood-sugar+tracker (pg2) | 5 | 0 | 0 | Depleted |
| diabetes+monitor (pg2) | 5 | 0 | 0 | Depleted |

### Notable Prospects
- **Jaap Korthals Altes** — Creator of Juggluco (431★), the most-starred Libre CGM bridge tool on GitHub. Major influencer in the CGM DIY community.
- **Rob Berwick** — Author of pylibrelinkup (33★), Python wrapper for the LibreLinkUp API. Core CGM infrastructure builder.
- **Kin Lane** — The API Evangelist, building Signos CGM API integrations. High-profile developer advocate.

### DB State (post-run)
- Total health-scout people: **278** (was 268 after Aug 9)
- Total health-scout emails: **~199** (was ~188 after Aug 9)
- API calls this run: 62

### Next Run Recommendations
- **Libre+glucose+API page 2** — 4/4 hit rate on page 1, community appears FRESH
- **Dexcom+API+bridge page 2** — Juggluco was page 1; page 2 likely has more bridge builders
- **"Freestyle Libre" bridge OR uploader** — brand-name variant may surface different repos
- **"Nightscout" uploader OR bridge NOT Tidepool** — non-Tidepool plugin authors
- **Skip permanently:** Tidepool (saturated), blood-sugar tracker (depleted), DIY looping (depleted), inflammation/GLP-1/ozempic (depleted), metabolic page 3+ (non-health repos)
