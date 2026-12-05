# Health Scout — Aug 16 Run (Cron Session)

## Summary: 11 new leads | 59 API calls | 18 raw → 5 dupe + 2 bad → 11 inserted

### Run Context
- **Date:** Aug 16, 2026
- **Mode:** Cron job (no user present)
- **Method:** GitHub API — page 1 of 5 fresh categories + page 2 of 6 high-yield
- **Raw leads:** 18 → **11 new + 11 emails** (after dedup)
- **7 leads filtered:** 5 already in DB, 1 org name (Smart Insulin Pump project), 1 HF no-reply (nielit ropar)

### Leads Inserted (11 new)

| # | Name | Email | Category | Repo |
|---|------|-------|----------|------|
| 1 | Tracy Wendy | tracywendie03@gmail.com | diabetes+risk+prediction | Wendie71/diabetes-risk-prediction (0★) |
| 2 | Rawan Daas | rawan.saryD@gmail.com | diabetes+dashboard | RawanDaas1/Diabetes-Prediction (0★) |
| 3 | Amber Raizel Keller | raizel122006@gmail.com | diabetes+dashboard | dan-the-man7/diabetes-risk-predictor (0★) |
| 4 | Elvern Neylmav Tanny | elvernneylmav@gmail.com | blood+sugar+prediction p2 | vanyaayy/Blood-sugar-spike-prediction (1★) |
| 5 | Anushka Narula | anushkanarula01@gmail.com | blood+sugar+prediction p2 | WooTechnology/Type2-Diabetes-prediction (1★) |
| 6 | Sara Manzoor | saramanzoor76@gmail.com | diabetes+risk+prediction p2 | Sara12-2/Disease_Prediction (8★) |
| 7 | Lovnish Verma | princelv84@gmail.com | glucose+prediction+model p2 | lovnishverma/diabetespredictionstreamlit (5★) |
| 8 | Ian Fox | ifox@fb.com | glucose+forecast p2 | igfox/multi-output-glucose-forecasting (55★) |
| 9 | Yixiang Deng | doggydeng@gmail.com | glucose+forecast p2 | yixiangD/AccurateBG (57★) |
| 10 | Ditikrushna Giri | diti.geek@gmail.com | diabetes+dashboard p2 | ditikrushna/End-to-End-Diabetes-Prediction (191★) |
| 11 | James Woglom | j@wogloms.net | diabetes+dashboard p2 | jwoglom/tconnectsync (176★) |

### Leads Filtered (7)

| Name | Email | Reason |
|------|-------|--------|
| Meet Nakrani | nakranimeet18@gmail.com | Already in DB (Aug 15) |
| Varsha V Nayak | varshavnayak2003@gmail.com | Already in DB (Aug 15) |
| Waqar Ali | w.ali2020838@gmail.com | Already in DB (Aug 15) |
| Adrian Theweny | adriantheweny03@gmail.com | Already in DB (Aug 15) |
| Ian Fox | ifox@umich.edu | Already in DB (same person, 2nd email — ifox@fb.com inserted) |
| Smart Insulin Pump project | sipgraduationproject@gmail.com | **ORG NAME** — not a real person |
| nielit ropar | nielitropar@users.noreply.huggingface.co | **HF NO-REPLY** — Hugging Face bot email |

### Category Breakdown

| Category | Raw | New | Status |
|----------|-----|-----|--------|
| `type2+diabetes+prediction` (p1) | 0 | 0 | ⛔ **DEPLETED** — zero repos on page 1 |
| `blood+sugar+prediction` (p1) | 2 | 1 | **THINNING** — 1/2 new (1 dupe) |
| `blood+sugar+prediction` (p2) | 2 | 2 | 🔥 **FRESH** — 2/2 new |
| `diabetes+risk+prediction` (p1) | 4 | 2 | **THINNING** — 2/4 new (2 dupes) |
| `diabetes+risk+prediction` (p2) | 1 | 1 | 🔥 **FRESH** — 1/1 new |
| `cgm+prediction+model` (p1) | 1 | 0 | ⛔ **SATURATED** — 1 dupe |
| `cgm+prediction+model` (p2) | 1 | 0 | **SKIP** — org name (Smart Insulin Pump project) |
| `diabetes+dashboard` (p1) | 2 | 2 | 🔥 **YIELDING** — 2/2 new |
| `diabetes+dashboard` (p2) | 2 | 2 | 🔥 **FRESH** — 2/2 new |
| `glucose+prediction+model` (p2) | 2 | 1 | **MEDIUM** — 1 new, 1 HF bot |
| `glucose+forecast` (p2) | 3 | 2 | 🔥 **FRESH** — 2 new (Ian Fox 2nd email dupe) |

### New Saturation Discoveries (Aug 16)

| Category | Reason |
|----------|--------|
| `type2+diabetes+prediction` | **DEPLETED** — 0 repos on page 1 |
| `cgm+prediction+model` (p1) | **SATURATED** — now fully saturated (1 dupe, was 2/3 new Aug 15) |
| `blood+sugar+prediction` (p1) | **THINNING** — down from 2/2 new (Aug 15) to 1/2 new |
| `diabetes+risk+prediction` (p1) | **THINNING** — down from 3/4 new (Aug 15) to 2/4 new |

### Page 2 Discoveries (all fresh, first harvest)

| Category | Yield | Stars range |
|----------|-------|-------------|
| `blood+sugar+prediction` (p2) | 2/2 new | 1★ |
| `diabetes+risk+prediction` (p2) | 1/1 new | 8★ |
| `glucose+forecast` (p2) | 2/2 new | 55-57★ — **strong leads** |
| `diabetes+dashboard` (p2) | 2/2 new | 176-191★ — **strong leads** |
| `glucose+prediction+model` (p2) | 1/2 new (1 HF bot) | 5★ |

### Bot Discovery: Hugging Face no-reply email

The email `nielitropar@users.noreply.huggingface.co` passed the `is_bad_email()` filter because `BAD_EMAIL_PATTERNS` only checks for `noreply.github.com` and `users.noreply.github.com`. The Hugging Face equivalent uses a different domain pattern. Consider adding `users.noreply.huggingface.co` to filter patterns, or check for `users.noreply.` as a prefix pattern.

### DB State (post-run)
- Total health-scout people: **355** (was 344 after Aug 15)
- Total health-scout emails: **280** (was 269 after Aug 15)
- API calls this run: 59

### Next Run Recommendations
- `blood+sugar+prediction` (page 3) — page 2 was 2/2 new
- `diabetes+risk+prediction` (page 3) — page 2 was 1/1 new
- `glucose+forecast` (page 3) — page 2 was 2/2 new
- `diabetes+dashboard` (page 3) — page 2 was 2/2 new
- `glucose+prediction+model` (page 3) — page 2 was 1 new
- `cgm+prediction+model` (page 3) — page 2 was only an org name, page 3 may still yield
- Consider entirely new angle: `T1D+prediction` or `HbA1c+prediction`
