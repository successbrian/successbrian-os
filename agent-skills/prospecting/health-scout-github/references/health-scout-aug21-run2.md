# Health Scout — Aug 21 run #2 (retinopathy page-depth vein)

~100% saturated niche. Web search (Reddit/Twitter/health forums) still dead. Retinopathy page-depth remains the only productive vein.

**Depths mined:** `diabetic+retinopathy+detection` p29-31, `segmentation` p19-21, `classification` p16-18. sort=stars, per_page=8, 4 repos/page.

**Result: 9 raw → 8 net-new** (1 email-dupe skipped pre-insert: Yassine Cherief / fy_cherief@esi.dz, already in DB from Aug 20 run #3). 42 API calls.

New leads (DB IDs 245599050–245599058):
| Name | Email | Repo |
|------|-------|------|
| Rinav Gupta | rinavgupta@gmail.com | Rinav07/Eye-QScan |
| Kiran Kumar Guvvala | kirankumarguvvala@gmail.com | kirankumar2613/Diabetic-Retinopathy-Detection-ResNet-DenseNet |
| Abhijit Deuri | deuriabhijit01@gmail.com | Abhi76/Optic-Disc-Detection-from-Retinal-Images |
| Roshan Upadhyay | roshanupadhyay.projects@gmail.com | RoshanUpadhyay02/Diabetic-Retinopathy-Detection |
| Meher Boulaabi | boulaabimeher.54@gmail.com | boulaabimeher/A-Deep-Learning-System-for-Diabetic-Retinopathy |
| Rohan Goparaju | goparajurohan41@gmail.com | RohanGoparaju028/Segmentation-of-Retinal-Blood-Vessel-SVD |
| Omar Ashri | omar.ashry3537.oa@gmail.com | omarashri/Diabetic-Retinopathy-Classification-System |
| Indronil Bhattacharjee | ibprince.2489@gmail.com | Indronil-Prince/Thesis-Diabetic-Retinopathy-Classification |

All tagged `health` + `diabetes` (diabetic retinopathy = diabetes complication).

**Name normalizations applied:**
- `Guvvala Kiran Kumar` (surname-first, South Indian/Telugu) → first=`Kiran Kumar`, last=`Guvvala` (email local `kirankumarguvvala` confirms order).
- `CHERIEF Yassine` (surname-caps, French order) → dupe, skipped (already in DB).
- `Indronil Bhattacharjee Prince` → first=`Indronil`, last=`Bhattacharjee` ("Prince" = handle suffix from username `Indronil-Prince`).

**Next run:** detection p32+, segmentation p22+, classification p19+. Vein approaching exhaustion — expect 3-7 net-new/run; rotate the cron slot soon. Cumulative ~1059 people / ~1042 emails.

**Note:** people.people_id_seq has a 1-ID gap (245599057 consumed by a concurrent insert from another process mid-transaction) — normal under concurrent load, no action needed.
