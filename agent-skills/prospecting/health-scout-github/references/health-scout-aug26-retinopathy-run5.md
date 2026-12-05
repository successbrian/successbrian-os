# Health Scout — Aug 26 Retinopathy Page-Depth Run #5

**Verdict:** 7 net-new people / 7 emails from 9 raw (1 dupe, 1 bad-name skip). 49 API calls.
DB IDs **263170777–263170783**. Cumulative 1114→1121 people / 1097→1104 emails.

**Vein:** diabetic-retinopathy page-depth (sort=stars) — continuing the last productive source.

| Page depth mined | Result |
|---|---|
| detection p65–69 | 3 leads (p66×2, p67); p65/p68/p69 empty |
| classification p50–54 | 6 leads (p50, p51×2, p52, p54×2); p53 empty |

## Leads inserted (all net-new, email-deduped against people.emails)

| First | Last | Email | Repo |
|---|---|---|---|
| Prabhjot | Singh | prabhjotchugh0805@gmail.com | prabhjotschugh/Blindness-Detection |
| Atharva | Kocharekar | atharvakocharekar0@gmail.com | Atharvax16/Comparative-Study-for-Diabetic-Retinopathy-Detection-and-Interpretability-methods |
| Tanoo | Joyekurun | tanoo.joyekurun2@umail.uom.ac.mu | tanoojoy/diabetic-retinopathy |
| Aryan | Dhankani | aryandhankani@gmail.com | aryan-dhankani/Diabetic-Retinopathy-Detection-Classification |
| Aditi | Jain | aditij476@gmail.com | Dhanvi699/Diabetic-Retinopathy-Severity-Classification |
| Paarth | Patel | pdpatel9@ncsu.edu | noteesh/Diabetic-Retinopathy-Severity-Classification |
| Victor | Lins | vlinsgurgel@gmail.com | Victor-Lins14/Diabetic-Retinopathy-Classification-Article |

## Skipped
- Bhaskarjyoti Sarma (bhaskarjyotisarma85@gmail.com) — email dupe (already in DB)
- "vincent in hsinchu" (vincent0910628007@gmail.com) — bad name (single-name git author, "in hsinchu" is a location not a surname)

## Name normalizations applied
- `Aditi jain` (lowercase) → title-cased → Aditi Jain.

## Tags
`ARRAY['health','diabetes','blood-sugar']` (diabetic retinopathy = diabetes/blood-sugar complication).

## Operational notes
- Patched `time.sleep(3)` → `time.sleep(7)` in `scripts/health_github_harvest.py` before this run — 10 page searches completed with zero 403s (run #4's sleep(3) blew the search bucket). Confirmed the fix works.
- detection p65/p68/p69 and classification p53 returned zero leads — the vein is thinning at this depth, but detection repo (3,188 total) is still deep overall.

## Next run pointers (to apply to script)
- detection p70–74
- classification p55–59
