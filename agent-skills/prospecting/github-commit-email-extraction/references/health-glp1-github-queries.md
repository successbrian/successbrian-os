# Health / GLP-1 / Glucose Monitoring — GitHub Queries

Session: Aug 6, 2026 — Health Scout cron job. Traditional social media (Reddit, Twitter, health forums) returned zero person-level results. Pivoted entirely to GitHub commit extraction.

## Discovered Repos

### Glucose Monitoring / CGM
| Repo | Stars | Description | Key Contacts |
|------|-------|-------------|-------------|
| `j-kaltes/Juggluco` | 431 | Android app for Freestyle Libre, Dexcom, AccuChek | Jaap Korthals Altes |
| `psjostrom/strimma` | 2 | Android CGM companion, Nightscout upload | (no personal emails) |
| `nimbleflux/glucose-sync` | 1 | Multi-vendor glucose sensor sync | Bart Hazen |
| `bretthoffman/glucose_guardian` | 0 | Glucose monitoring guardian | Brett Hoffman |
| `MBombeck/HealthLog` | 46 | Self-hosted health tracking PWA (glucose, BP, weight) | Marc-André Bombeck |
| `tidepool-org/data-science-simulator` | 8 | Blood glucose simulation | Cameron Summers, Mark Connolly, Shawn Foster, Pete Schwamb |

### GLP-1 / Semaglutide
| Repo | Stars | Description | Key Contacts |
|------|-------|-------------|-------------|
| `Nmilien34/Pepta` | 0 | GLP-1 Body Tracker | (student email, skip) |
| `ilodezis/vitals` | 11 | Self-hosted health data lake + GLP-1 tracking | Timur, Vladislav Akimov |
| `Satban/meetnishi` | 0 | GLP-1 nutrition companion | Satyam Bansal |
| `ayushgupta0610/glpill` | 0 | iOS app for GLP-1 pills (Rybelsus) | (no personal emails) |

### Diabetes Management
| Repo | Stars | Description | Key Contacts |
|------|-------|-------------|-------------|
| `geovannycordero/dia-balance` | 0 | Complete diabetes management toolkit | Geovanny Cordero |
| `faBolus-app/faBolus` | 0 | iOS app for Tandem remote bolus | (no personal emails) |

## GitHub API Search Queries That Worked

```bash
# Glucose monitoring apps
"https://api.github.com/search/repositories?q=glucose+monitor+app&sort=updated&per_page=10"

# Diabetes tracking/management
"https://api.github.com/search/repositories?q=diabetes+tracker+OR+management+app&sort=updated&per_page=10"

# GLP-1 / Ozempic / Semaglutide
"https://api.github.com/search/repositories?q=GLP-1+OR+ozempic+OR+semaglutide&sort=updated&per_page=10"

# CGM / Nightscout / xDrip
"https://api.github.com/search/repositories?q=CGM+OR+nightscout+OR+xdrip+glucose&sort=updated&per_page=10"
```

## Queries That Did NOT Yield Results

```bash
# Biohacking / quantified-self — returned mostly unrelated repos
"https://api.github.com/search/repositories?q=biohacking+OR+quantified-self+OR+nootropics&sort=updated&per_page=10"

# Weight loss — returned unrelated health/business repos
"https://api.github.com/search/repositories?q=weightloss+OR+metabolic+health+tracker&sort=updated&per_page=10"

# Inflammation — almost entirely academic research repos (R/Python analysis scripts)
"https://api.github.com/search/repositories?q=inflammation+tracker+OR+health+OR+diet&sort=updated&per_page=10"
```

## Session Results (Aug 7, 2026)

**8 leads inserted** (IDs 234959031–234959038) + 1 already existed (Chad Larson, ID 234957330), all with verified emails:

1. Tim Street — street.tj@gmail.com (Insulin-Kinetics)
2. Sebastiaan den Hertog — sebastiaan.denhertog@gmail.com (BloodSugar Garmin app)
3. Romain Blachier — romain.blachier@gmail.com (mounjaro-news, bilingual FR/EN)
4. Rohan Bhadvankar — rohanbhadvankar110@gmail.com (VitaFit, 2⭐)
5. Rahma Lindungi Laowo — rahmalindungilaowo@gmail.com (sadari AI diabetes assistant, 2⭐)
6. Abrar Khan — heyabrarkhan@gmail.com (CarbManager-Clone, 4⭐)
7. David Mosiah — mosiahdavid@gmail.com (wellness-cgm-mcp, "Levels-killer")
8. Ron Gage — rongage48185@gmail.com (cgm_exporter, Abbott Libre Prometheus)

Chad Larson (hippocratesdogood@gmail.com, ID 234957330) was already in DB from another campaign.

### New Repos Discovered (Aug 7)

| Repo | Stars | Description | Key Contacts |
|------|-------|-------------|-------------|
| `heyabrar/CarbManager-Clone` | 4 | Carb Manager clone, FitBit/Garmin integration | Abrar Khan |
| `amu255/nightscout-cgm-skill` | 3 | CGM data analysis skill | (noreply only) |
| `davidmosiah/wellness-cgm-mcp` | 1 | Local CGM MCP, "Levels-killer" | David Mosiah |
| `rongage48185/cgm_exporter` | 0 | CGM Prometheus exporter (Abbott Libre) | Ron Gage |
| `seuth325/foodscanner` | 0 | Ultra-processed food scanner | (noreply only) |

### New Search Queries (Aug 7)

```bash
# CGM/Dexcom/Libre — highest yield
"https://api.github.com/search/repositories?q=continuous+glucose+monitor+OR+CGM+OR+dexcom+OR+libre&sort=updated&per_page=10"

# Weight loss / GLP-1 tracking apps
"https://api.github.com/search/repositories?q=weight+loss+tracker+OR+ozempic+OR+wegovy+OR+mounjaro+app&sort=updated&per_page=10"

# Inflammation (low yield — academic repos)
"https://api.github.com/search/repositories?q=inflammation+tracking+OR+diet+OR+autoimmune+health+app&sort=updated&per_page=10"
```

## Session Results (Aug 6, 2026)

**10 leads inserted** (IDs 234911917–234911926), all with verified emails:

1. Jaap Korthals Altes — jaapkorthalsaltes@gmail.com (Juggluco, 431⭐)
2. Marc-André Bombeck — mbombeck@gmail.com (HealthLog, 46⭐)
3. Geovanny Cordero — geovanny@pm.me (dia-balance)
4. Satyam Bansal — satyam.bansal@gmail.com (meetnishi, GLP-1 nutrition)
5. Cameron Summers — cameron@tidepool.org (Tidepool)
6. Mark Connolly — mark.jude.connolly@gmail.com (Tidepool)
7. Shawn Foster — shawnmfoster@gmail.com (Tidepool)
8. Pete Schwamb — pete@schwamb.net (Tidepool)
9. Bart Hazen — bart@hazen.nu (glucose-sync)
10. Brett Hoffman — bretthoffman44@gmail.com (glucose_guardian)

Tags: `health, glp-1, glucose, developer`

## Niche Patterns

- **Glucose/CGM devs are the highest-yield segment** — these repos have active maintainers with personal emails in commits. Juggluco (431 stars) is the standout.
- **Tidepool.org** is a diabetes data non-profit — their repos yield multiple verified org emails plus personal addresses.
- **GLP-1-specific repos are newer/smaller** (0-11 stars) — fewer contributors but highly targeted audience.
- **Inflammation repos are academic** — almost all are R/Python analysis scripts for papers, not consumer apps. Low yield for prospecting.
- **Biohacking/quantified-self** repos are scarce on GitHub — the community lives on Reddit/forums, not code platforms.
- **Reddit blocks all scraping** (403 from curl, login-wall from browser). Don't retry — pivot to GitHub immediately.

## Session Results (Aug 14, 2026)

**9 leads inserted** (IDs 237021409–237021421, source='health-scout'), all with verified personal emails from git commits:

1. Livia Zaharia — liviazaharia2020@gmail.com (GlucoseDAO/sugar-sugar, glucose-prediction game)
2. Newton Winter — isoutthere@gmail.com (GlucoseDAO/sugar-sugar)
3. Dimitri Hilverda — dimitri@moving-in.nl (dimitrihilverda/glucose-display, Dexcom CGM ESP32)
4. Yoseph Franco — yosephfr@icloud.com (YosephFr/polar-app, T1D family companion)
5. Elishama Vayanza — vayanzaelishama@gmail.com (online-diabetes-monitoring)
6. Erik van Widenfelt — ew2789@gmail.com (meta-trial/meta-edc, Metformin prevention trial; clinical trials data-mgmt consultant)
7. Iacob Pastina — iacobpastina@gmail.com (iacobp/thecompoundgroup, consumer health portfolio)
8. Bruno Ambrozim — brunoambrozim@hotmail.com (sanovaapp/sanova, GLP-1 clinical app)
9. Harini Varma — harinivarma195@gmail.com (MeesaHarini/GLURO.AI, glucose nutrition roadmap)

### New Repos Discovered (Aug 14 — add to known bank)
`kavo91/peptide-pitstop` (6★, GLP-1 tracker, only noreply), `dimitrihilverda/glucose-display`, `waves-s/cgm-dashboard` (noreply), `shroominic/OpenGlucose` (db2002dominic@gmail.com, no last name → skip), `vulturetone/omascout` (proton.me, handle only → skip), `majewskibartosz/mounyaro` (noreply), `MichelNivard/GLP-1-chatter` (bot only), `sanovaapp/sanova`, `iacobp/thecompoundgroup`, `afterglow21/glucoscope` (noreply), `GlucoseDAO/sugar-sugar`, `MeesaHarini/GLURO.AI`, `hoeltb-code/strava-glucoseV2` (@.local → skip), `loki-mamv/glp1-md|ozempic-md|mounjaro-md` (company @mamv.co, no last name → skip), `YosephFr/polar-app`, `elishamavayanza/online-diabetes-monitoring`, `meta-trial/meta-edc`.

### Notes
- `people.people.id` NOW has a default `nextval('people.people_id_seq')` (was fixed since June) — the id-column sequence pitfall is resolved. Verified seq==max(id)==237021205 with no drift.
- DB pollution warning: `people.emails` for source='health-scout' contains ~dozens of FABRICATED placeholder emails (`*.glp1user@health-scout.local`, `*.inflammation@health-scout.local`, `*.a1clower@health-scout.local`, etc.) from prior rounds that failed web scraping and invented contacts. Do NOT replicate. Only insert git-commit-verified emails.
- Fresh search queries that yielded new repos this round: `glucose monitor OR CGM OR dexcom OR libre`, `GLP-1 OR ozempic OR semaglutide OR mounjaro OR wegovy`, `insulin OR blood sugar monitor app`, `nightscout OR xdrip OR tidepool diabetes`. The `peptide OR semaglutide OR tirzepatide tracker` query was polluted by unrelated "tracker" repos.

## Session Results (Aug 14 PM, Round 2)

**10 leads inserted** (IDs 237058136–237058145, source='health-scout'), all with git-commit-verified emails. 2 skipped as already-present (Sebastian Dumitrascu / Arpit Jha existed under other sources):

1. Jurgen Becker — jurgenb@axconsultgroup.com (AX-Consult-Group/medical-Rabivy-AI-engine, GLP-1 drug AI engine)
2. Tilabo Williamson — tilabow@axconsultgroup.com (same repo)
3. Pulin Kumar — pulin4122001@gmail.com (Pulin412/mealplan-plus, diabetes diet tracker)
4. Edward Punzalan — its07edward@gmail.com (EdwardPunzalan/glp1-care-gap-copilot)
5. Liam Jones — liamajones2005@gmail.com (LiamJones05/GlucoBuddy)
6. Rhyse Bendell — rhyben94@gmail.com (rhyse-bendell/macrofitting)
7. Winfred Gatua — winfredgatua13@gmail.com (winfrednyoroka/iv-rcts-bs-glp1ra, GLP1RA bariatric IV analysis)
8. Ghislian Chigozie — chigozieghislian@gmail.com (chighislian/Granmas_app, elderly health)
9. Mark Carlisle — markcarlisleaigpt@gmail.com (markcarlisleaigpt/perioperative-diabetes-medication-management-app)
10. Dilay Dikbiyik — dilaydikbiyik@gmail.com (dilaydikbiyik/diabetesTrackingSystem)

### New Repos Mined (mark exhausted: all these are now harvested)
`poml88/FLwatch` (20★, noreply only), `snapmeasureai/website` (18★, org noreply), `louisophie/BG_record` (gmail but handle-only name → skip), `AX-Consult-Group/medical-Rabivy-AI-engine` (2 leads), `Pulin412/mealplan-plus` (Pulin Kumar), `Adta27/SugarPal` (first-name-only), `lukaswiklund/awtrix` (Lukas Wiklund, hej@lukaswiklund.se — has last name but personal .se domain; can harvest next round), `waves-s/cgm-dashboard` (noreply), `April-Taylor/April-Taylor` (noreply, name only), `EdwardPunzalan/glp1-care-gap-copilot`, `robinallainmkg/glp1` (handle-only), `LiamJones05/GlucoBuddy`, `rhyse-bendell/macrofitting`, `winfrednyoroka/iv-rcts-bs-glp1ra`, `chighislian/Granmas_app`, `liviucozac/DiabEasy` (Sebastian Dumitrascu already in DB), `arj87/DBPS` (Arpit Jha already in DB), `hraaaaf/IAMINA-MVP` (noreply), `Fatma354/sugar_wise` (handle-only), `markcarlisleaigpt/perioperative-diabetes...`, `dilaydikbiyik/diabetesTrackingSystem`, `GenetAboye/diabaid_nexus` (noreply).

### Notes (Round 2)
- `api-evangelist/*` repos (ultrahuman, dexcom, livongo, levels-health, glooko, etc.) are auto-generated API-documentation repos — zero personal emails. Skip entire org.
- Many 0★ repos are student ML projects ("diabetes prediction") with noreply-only commits — low yield, skip.
- `lukaswiklund/awtrix` is a fresh candidate (Lukas Wiklund, Dexcom G7 + Claude usage display) — personal domain email `hej@lukaswiklund.se`, harvestable next round as it's clearly a real person (first+last name present).

## Session Results (Aug 17, 2026)

**18 leads inserted** (IDs 237512690–237512707, source='health-scout'), all git-commit-verified emails. 2 skipped as already-in-DB (Yannis Karagiannidis, Ben West).

### KEY DISCOVERY: `nightscout/cgm-remote-monitor` is a UNTAPPED GOLDMINE
The flagship Nightscout CGM repo (not in the prior bank — only `data-science-simulator` and `nocturne` were mapped). `--depth 100` yielded 40+ real names with personal emails in ONE pass. 13 inserted this round (Adam Harrison, Alim Hassam, Andrew Dixon, Andrew Warrington, Benedikt Bauer, Brian Hanifin, Bryan Bassett, Cas Eliëns, Christopher Fredregill, Daniel Harrelson, Dan Piessens, Darren Lee, Bartłomiej Szubert). **Re-mine at deeper depth (300+) next round — this repo has hundreds more contributors.**

### `nightscout/nocturne` (108★) = EXHAUSTED
C# next-gen platform, but history is squashed — only 1 commit ("Rhys", noreply.github.com). Not harvestable. Skip.

### New repos harvested (add to bank, all now mined)
`jackwallner/simpleglp` (Jack Wallner, Swift GLP-1 shot tracker), `scottlawrieai/wegovy-sentinel` (Scott Lawrie, Python), `thejdubb02/my-glp-shot` (Justin Willhite, JS GLP-1/Tirzepatide E2E tracker), `beilerman/DiabetesGuide` (Brad Eilerman, medpeds@gmail.com), `matthew-hoctor/IHS-DM2-CME-feed` (Matthew Hoctor, McGill), `giankar/us-glp1-prices` + `giankar/mounjaro-prices` (Yannis Karagiannidis — already in DB).

### Handle-only repos (skip — no real names in commit or profile)
`bshadyboi/protocol-tracker`, `msloskey-I-Want-That/Mounjaro_tracker`, `tharu0203/cgm-Analyzer`, `u8901006/GLP1-brain` (CY.LEE), `Carolaunfading944/chia-mcp`, `Extl2/mounjaro_flow`, `GeeUwell/saude-semanal-digest`, `peisenh/loop-cr-review` (empty).
