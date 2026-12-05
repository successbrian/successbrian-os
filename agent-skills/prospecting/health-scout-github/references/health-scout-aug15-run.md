# Health Scout — Aug 15 Run (Cron Session)

## Summary: 8 new leads | 58 API calls | 19 raw → 10 dupe + 1 bot → 8 inserted

### Run Context
- **Date:** Aug 15, 2026
- **Mode:** Cron job (no user present)
- **Method:** GitHub API — page 1 of 10 categories + page 2 of 5 high-yield
- **Raw leads:** 19 → **8 new + 8 emails** (after dedup)
- **11 leads filtered:** 10 already in DB, 1 AI bot (Cursor Agent)

### Leads Inserted (8 new)

| # | Name | Email | Category | Repo |
|---|------|-------|----------|------|
| 1 | vineet vyas | vyasvineet7@gmail.com | blood+sugar+prediction | vineetvyas7/Heart-Disease-Prediction (0★) |
| 2 | Meet Nakrani | nakranimeet18@gmail.com | blood+sugar+prediction | nakranimeet18/Heart-Disease-Prediction (1★) |
| 3 | Adrian Theweny | adriantheweny03@gmail.com | cgm+prediction+model | AdrianTheweny/CGM-hypoglycemia-prediction (1★) |
| 4 | Jack Mislinski | jackmis610@gmail.com | cgm+prediction+model | jackmis610/bioML (0★) |
| 5 | Syed Mossaraf Hossain | syedmossarafhossain@gmail.com | diabetes+risk+prediction | syedmossarafhossain/smh-Diabetes_Risk_prediction (0★) |
| 6 | Waqar Ali | w.ali2020838@gmail.com | diabetes+risk+prediction | waqi786/Diabetes_Prediction_BRFSS (1★) |
| 7 | Yahvi Tamta | yahvi2406@gmail.com | diabetes+risk+prediction | yahvi-tamta/Type-2-Diabetes-Prediction-Model (0★) |
| 8 | Bhawna Jha | bhawnajha3105@gmail.com | diabetes+dashboard+OR+analytics | bhawna31/Machine-Learning-Based-Diagnosis-of-Diabetes (0★) |

### Leads Filtered (11)

| Name | Email | Reason |
|------|-------|--------|
| palak sachan | palakssachan@gmail.com | Already in DB (Aug 14) |
| Mohammed Hisham | hishammuhammed085@gmail.com | Already in DB (Aug 14) |
| Lucas Ancieta | infloopdev@gmail.com | Already in DB (Aug 14) |
| Nadia Aimandi | nadia.aimandi@gmail.com | Already in DB (Aug 14) |
| Andrea Leonardi | leoandrea14a@gmail.com | Already in DB (Aug 14) |
| Kin Lane | kinlane@gmail.com | Already in DB |
| Kin Lane | kin@apievangelist.com | Already in DB |
| Arpit Jha | arpit.jha0307@gmail.com | Already in DB (Aug 14) |
| Varsha V Nayak | varshavnayak2003@gmail.com | Already in DB |
| Shaun Benetti | shaun.benetti@gmail.com | Already in DB |
| Cursor Agent | cursoragent@cursor.com | **AI BOT** — Cursor IDE auto-commit |

### Category Breakdown

| Category | Raw | New | Status |
|----------|-----|-----|--------|
| `blood+sugar+prediction` | 2 | 2 | 🔥 **HIGH** — 2/2 new! Brand-new untapped vein. Page 2 untested. |
| `diabetes+risk+prediction` | 4 | 3 | 🔥 **HIGH** — 3/4 new (1 dupe). Page 2 untested. |
| `cgm+prediction+model` | 3 | 2 | **MEDIUM** — 2/3 new (1 bot). Page 2 untested. |
| `diabetes+dashboard+OR+analytics` | 1 | 1 | **MEDIUM** — 1/1 new |
| `diabetes+data+visualization` | 2 | 0 | ⛔ **SATURATED** — page 1 all dupes from Aug 14 |
| `wearable+glucose+sensor` | 5 | 0 | ⛔ **SATURATED** — page 1 all dupes from Aug 14 |
| `glucose+prediction+model` (page 1) | 1 | 0 | ⛔ **SATURATED** — Arpit already in DB (was 4/5 new Aug 8) |
| `glucose+forecast+OR+prediction` | 1 | 0 | ⛔ **SATURATED** — Shaun already in DB |

### New Saturation Discoveries (Aug 15)

| Category | Reason |
|----------|--------|
| `diabetes+data+visualization` | Page 1 now all duplicates (was 4/4 new Aug 14) |
| `wearable+glucose+sensor` | Page 1 now all duplicates (was 3/3 new Aug 14) |
| `glucose+prediction+model` (page 1) | Exhausted — only Arpit found, already in DB |
| `glucose+forecast+OR+prediction` (page 1) | Exhausted — only Shaun found, already in DB |

### New Fresh Veins Discovered (Aug 15)

| Category | Yield | Recommendation |
|----------|-------|----------------|
| `blood+sugar+prediction` | 2/2 new | **Page 2 immediately.** Brand-new untapped vein. |
| `diabetes+risk+prediction` | 3/4 new | **Page 2 immediately.** High-yield fresh vein. |

### Bot Discovery: Cursor Agent

The name "Cursor Agent" from `cursoragent@cursor.com` passed the `is_bad_name()` filter because "Cursor" and "Agent" are both 2+ chars and it's not in BAD_NAME_PATTERNS. Cursor is an AI IDE. Add `cursor` to bad name patterns. Also watch for similar AI tool names: `windsurf`, `copilot`, `cline`, `aider`, `devin`.

### DB State (post-run)
- Total health-scout people: **344** (was 336 after Aug 14)
- Total health-scout emails: **269** (was 259 after Aug 14)
- API calls this run: 58

### Next Run Recommendations
- `blood+sugar+prediction` (page 2) — page 1 was 2/2 new
- `diabetes+risk+prediction` (page 2) — page 1 was 3/4 new
- `cgm+prediction+model` (page 2) — page 1 was 2/3 new (1 bot)
- `type2+diabetes+prediction` — still untested entirely
- `glucose+prediction+model` (page 2) — Aug 8 page 2 was untested, try before fully depleting
