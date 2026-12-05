# Health Scout — Aug 26 Retinopathy Page-Depth Run #4

**Verdict:** 8 net-new people / 8 emails from 8 raw (0 dupes). 39 API calls.
DB IDs **262130463–262130470**. Cumulative 1106→1114 people / 1111→1119 emails.

**Vein:** diabetic-retinopathy page-depth (sort=stars) — the last productive source at ~100% niche saturation.

| Page depth mined | Result |
|---|---|
| detection p60–64 | 5 leads (p60, p62, p63×2, p64) |
| classification p47–49 | 3 leads (p48×2, p49) |
| classification p50–51 | ⛔ **403 rate limit exceeded** (search bucket) — RE-DO next run |

## Leads inserted (all net-new, email-deduped against people.emails)

| First | Last | Email | Repo |
|---|---|---|---|
| Aishwarya | Singh | aishwaryasingh0818@gmail.com | combatantash/Diabetic-Retinopathy-Grade-Detection-using-CNN |
| Mothe | Navadeep Reddy | mothenavadeepreddy2006@gmail.com | navadeep26-reddy/AUTOMATED-LESION-BASED-DETECTION-OF-DIABETIC-RETINOPATHY- |
| Pratham | Sahay | pratham.sahay2019@vitstudent.ac.in | pratham12s/Diabetic-Retinopathy-Detection-Using-Machine-Learning-Algorithm |
| Hazem | Bakkar | hazem.bakkar@hotmail.com | hazem1379/Blindness-Detection |
| Kunal | Sharma | kunalsharma173.ks@gmail.com | kunalsharma173/Revolutionizing-Eye-Health-AI-Driven-Diabetic-Retinopathy-Detection |
| Nilesh | Verma | me@nileshverma.com | TechyNilesh/diabetic-retinopathy-classification |
| Girish | Kumar | girishakula6@gmail.com | girishakula6/Diabetic-Retinopathy-Classification |
| Mohlo | Maz | mohlodi05@gmail.com | Masekoane/diabetic-retinopathy-cnn |

## Name normalizations applied (manual)
- `Hazem W Bakkar` → dropped middle initial `W` → first=Hazem, last=Bakkar.
- `mothe navadeep reddy` (all-lowercase git author) → title-cased → Mothe / Navadeep Reddy (surname-first Indian convention; pipeline enrichment handles the rest).

## Tags
`ARRAY['health','diabetes','blood-sugar']` (diabetic retinopathy = diabetes/blood-sugar complication; base `health` always applied).

## Key operational finding (now a SKILL.md pitfall)
`time.sleep(3)` between page-depth search calls is **insufficient** — 10 page searches at sleep(3) blew the 10 req/min search bucket, 403ing the last 2. Use sleep(6) or cap ~8 pages/run.

## Next run pointers (already applied to `scripts/health_github_harvest.py`)
- detection p65–69
- classification p50–54 (re-do p50/p51 which rate-limited, then advance)
