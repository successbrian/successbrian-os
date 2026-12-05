# Health Scout — Aug 22 run #3 (retinopathy page-depth vein, continued)

~100% saturated niche. Web search (Reddit/Twitter/health forums) dead — skipped per skill doctrine. Retinopathy page-depth remains the only productive vein.

**Depths mined:** `diabetic+retinopathy+detection` p55-59, `classification` p42-46. sort=stars, per_page=8, 4 repos/page. 48 API calls (time.sleep(3) between page search calls). Search bucket 10/10 at start — all calls landed within budget.

**Result: 6 raw → 5 net-new** (1 dupe: Munna Das — dasmrpmunna93411@gmail.com already in DB, caught by email pre-query). 5 people + 5 emails inserted. DB IDs 250802108–250802112.

| Name | Email | Repo |
|------|-------|------|
| Phan Hoang | hoangphan0710@gmail.com | huyhoang17/diabetic-retinopathy-detection-deep-learning (1★) |
| Sai Gaddam | gaddamsai7989@gmail.com | sai1650/Diabetic-Retinopathy--colorized-image-detection (1★) |
| Mitesh Panda | miteshpanda2274@gmail.com | MiteshPanda/hybrid-diabetic-retinopathy-detection-model (1★) |
| Aravind Inish | aravindinish2079@gmail.com | AravindInish/Diabetic_Retinopathy_Detection_DL_Model (1★) |
| Hirula Abesignha | hirulapinibinda01@gmail.com | HirulaAbesignha/diabetic_retinopathy_preprocessing (1★) |

All tagged `health` + `diabetes`. `primary_email` + `extra_data` (repo/stars/topic) populated on the person row.

**Name-cleanup fix applied this run (to /tmp script):** added `clean_name()` helper that (a) strips degree suffixes with periods (`M.S.`, `Ph.D.`, etc.), (b) strips honorifics `sk/syed/haji/mohd/mohammed/shk/shaykh` in addition to `dr/mr/mrs/ms/prof/md`, (c) strips a leading single-letter initial (`M. Arslan Hafeez` → Arslan Hafeez), and (d) title-cases ALL-CAPS parts (`SK MAINUL ISLAM` → Mainul Islam). No `M.`-initial or `SK`-honorific slips this run.

**Next run:** detection p60+, classification p47+. Both veins still yielding (5 net-new / 10 pages). Segmentation permanently dead. Cumulative ~1106 people / ~1089 emails.
