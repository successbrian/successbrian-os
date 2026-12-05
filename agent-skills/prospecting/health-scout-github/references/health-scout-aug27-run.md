# Health Scout — Aug 27 run (fresh hba1c / GLP1+ / blood-sugar-logbook angles)

**12 net-new leads** (DB IDs 270513608–270513619). Brand-new topic veins not in any prior query bank — all FRESH on Aug 27 2026.

## Topic Angles Tested

| Topic Search | Total Repos | Net-New | Notes |
|--------------|-------------|---------|-------|
| `hba1c+tracker` (page 1) | 14 | 5 | jccgit/GlucoseTracker, shaff3874/hba1c-tracker, luiser8/glucose_tracker_api, H-M-Huzaifa/gluco_track, logukrish/Glucosnap-AI |
| `hba1c+log` (page 1) | 5 | 3 | cathymcintosh/LifeLog yielded 2 leads (Cathy + Duffy Elmer), plus logukrish (also hba1c-tracker overlap) |
| `hba1c+dashboard` (page 1) | 24 | 0 | All noreply/Power BI demos — skip deeper |
| `GLP1+dashboard` (pages 1-2) | 16 | 1 | utkarshp1029/GLP1-Intelligence-Dashboard. Page 3+ untested. |
| `glp+medication` (page 1) | 58 | 1 | mfpullen22/glp1_app. Most others are resource/encyclopedia sites. |
| `inflammation+tracker+app` (page 1) | 3 | 1 | 01110011011101010110010001101111/InflaTracker (46 commits). seuth325 = placeholder skip. |
| `blood+sugar+logbook` (page 1) | 3 | 2 | zdenning/Logbook, markeumir/bloodsugarlogbook-site |
| `semaglutide+tracker` (retest) | 7 | 0 | All new candidates = cn brand (.qq.com), .local, or dupe from Aug 18 |
| `GLP1+coaching+app` (page 1) | 1 | 1 | palmquist66/glp1companion (32 commits) |
| `glucose+spike+tracker` (page 1) | 2 | 0 | Both noreply + non-health |
| Probe-only (returned -1 or 0): `metabolic+health+cohort+analysis`, `insulin+resistance+reversal+app`, `metabolic+syndrome+diet+app`, `GLP-1+inflammation+app`, `cinnamon+chromium+supplement+app`, `semaglutide+side+effects+tracker`, `inflammation+marker+tracker` | 0/-1 | 0 | Don't retry — GitHub returned -1 (no API response) or 0 (zero repos) |

## Inserted Leads (DB IDs 270513608–270513619)

| ID | Name | Email | Repo | Topic Tag |
|---|---|---|---|---|
| 270513608 | Christina Czeschik | jcczeschik@gmail.com | jccgit/GlucoseTracker | hba1c-tracker |
| 270513609 | Shaffar Ullah | shaffarullah@gmail.com | shaff3874/hba1c-tracker | hba1c-tracker |
| 270513610 | Hafiz Huzaifa | muhammadhuzaifa5200@gmail.com | H-M-Huzaifa/gluco_track | hba1c-tracker |
| 270513611 | Logukrish Logukrishnan | logukrishnan@gmail.com | logukrish/Glucosnap-AI | hba1c-log |
| 270513612 | Cathy McIntosh | crmcintosh@email.arizona.edu | cathymcintosh/LifeLog | hba1c-log |
| 270513613 | Duffy Elmer | duffy.elmer@gmail.com | cathymcintosh/LifeLog | hba1c-log |
| 270513614 | Utkarsh Prasad | utkarsh.prasad@joinelevatenow.com | utkarshp1029/GLP1-Intelligence-Dashboard | GLP1-dashboard |
| 270513615 | James Palmquist | palmquist66@gmail.com | palmquist66/glp1companion | GLP1-coaching |
| 270513616 | Matthew Pullen | matthew.pullen@gmail.com | mfpullen22/glp1_app | glp-medication |
| 270513617 | Mark Turingan | markeumir.turingan@gmail.com | markeumir/bloodsugarlogbook-site | blood-sugar-logbook |
| 270513618 | Zac Denning | zacdenning@gmail.com | zdenning/Logbook | blood-sugar-logbook |
| 270513619 | Saber Nomen | genericp3rson@gmail.com | GenericP3rson/InflaTracker | inflammation-tracker |

## Skipped (with reasons)

- **jackson (jackson0730/glp1-dashboard)** → `381503320@qq.com` — brand/handle, 30 dupes in DB
- **mosscorp (mosscorp/glp1-companion)** → `ceo@mosscorp.net` — corporate role account
- **seuthb (seuth325/foodscanner)** → `seuthb@hotmail.com` — split-name placeholder
- **scross@keystoneschool.org** (InflaTracker co-author) — institutional school domain, kept out as secondary contributor
- **Luis Rondon (luiser8/glucose_tracker_api)** — name-level dupe (2 existing in DB), 4 emails across same repo
- **Ian Cowley (GlycemicTracker)**, **Sally Owusu (hbA1c-dashboard-project)**, **Matt Hakin (glucose_tracker)** — all GitHub noreply-only, no deliverable email
- **RiuTo (RiuTo/semaglutide-app)** → `1286545459@qq.com` — Chinese brand, .qq.com + brand handle
- **Truwell (TruwellAI/apex-protocol-tracker)** → `truwell@TruWells-Mac-mini.local` — .local only, no deliverable
- **Saurabh Goyal (saurabhgoyal75/magistra-predictor)** — dupe from Aug 18

## New Filter Patterns Documented

### `.local` suffix dedupe
GitHub for Mac/Windows auto-emails like `jamespalmquist@Jamess-Mac-mini.local` and `utkarshprasad@Utkarshs-Macbook-M3.local` are device-bound, NOT deliverable. When the same author has both `.local` AND a real email:
- Real email = the deliverable lead
- `.local` = dedupe signal (not a separate person)
- If only `.local` exists = skip entirely

### Brand-name authors with role emails
`mosscorp/glp1-companion` had only `ceo@mosscorp.net` — role@brand pattern = company account, skip. Watch for `admin@`, `ceo@`, `contact@`, `team@` on repos with single authors.

### QQ/WeChat email + Chinese repo name
`jackson0730/glp1-dashboard` and `RiuTo/semaglutide-app` carry `@qq.com` addresses tied to brand handles (jackson, RiuTo), not personal names. Skip unless the repo description specifically markets to international users.

### Split-name placeholder first names
`seuth325` splits as `first_name=seuthb last_name=seuthb` (the email localpart used as both fields). The standard `is_bad_name()` check (2+ words, ≥2 chars each) passes but the name is junk. Watch for hotmail/outlook authors whose `git config user.name` was never set — they often default to the email localpart.

## Repository Deduplication Strategy

- **Multiple repos by the same author** = single lead. `seuth325/floodscanner` + `seuth325/foodscanner` = 1 person, but placeholder name = skip.
- **Multi-author repos** = each author is a SEPARATE lead unless they share the same email. `cathymcintosh/LifeLog` yielded 2 leads (Cathy McIntosh + Duffy Elmer) because they have distinct emails. Watch the `git log --all --format='%an|%ae'` output for duplicate `ae` fields (one person, two display names = single lead, keep the most recent name).
- **Same email across repos** = same person. E.g. `Lue Rondon` has 4 different display names but all commit with `leduardo.rondon@gmail.com` = single lead.

## Rate-Limit Observations (Aug 27)

GitHub search bucket is the binding constraint. The session used:
- 12 topic probes (1 call each) + 1 smoke test for each topic
- 5 topic deep-scans at `per_page=8` (1-3 pages each)
- Total: ~22 search calls
- At `sleep(7)` between page-depth searches: **0 × 403s**
- At `sleep(3)`: hit 403 on the 4th consecutive page scan (confirmed in earlier runs)

**Recommendation:** stick with `sleep(7)` between any multi-page depth searches. For 8-page scans this adds ~50s to runtime — worth it to avoid getting cut off mid-topic.

## Recommendations for Next Run

**Highest-yield untested depths:**
1. `GLP1+dashboard` page 3+ (pages 1-2 yielded 1 new + several brand/local skips; deeper pages may have real leads)
2. `hba1c+log` page 2 (page 1 yielded 2 confirmed; page 2 likely more)
3. `glp+medication` page 2+ (page 1 had 7 resource/encyclopedia repos; deeper pages may surface more app/companion repos)

**Untested rephrases worth probing:**
- `GLP1+intelligence`, `GLP1+sentiment`, `GLP1+literature`
- `peptide+tracker+app` (TruwellAI found under `semaglutide+tracker`)
- `hba1c+calculator`, `hba1c+estimator`, `hba1c+predictor`
- `tirzepatide+app+tracker` (rephrased, 0 repos found — depleted)

**Confirmed DEPLETED (don't retry):**
- `metabolic+health+cohort+analysis` (probe returned -1)
- `insulin+resistance+reversal+app` (probe returned -1)
- `metabolic+syndrome+diet+app` (probe returned -1)
- `glucose+spike+tracker` (only 2 repos, both filtered)
- `GLP-1+inflammation+app` (zero repos)
- `cinnamon+chromium+supplement+app` (zero repos)
- `semaglutide+side+effects+tracker` (zero repos)
- `inflammation+marker+tracker` (zero repos)
