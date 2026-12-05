# Health Scout — Aug 24 Retinopathy Page-Depth Run #7

**Verdict:** 6 net-new people / 6 emails from 8 raw (2 email dupes). DB: people 1131→1137, emails 1114→1120.
Two passes: main (detection p75-79, classification p60-64 = 47 API calls) + push (detection p80-81, classification p65-66).

**Vein:** diabetic-retinopathy page-depth (sort=stars) — the last productive source.

| Page depth mined | Result |
|---|---|
| detection p75-79 | 4 leads (p76, p78×2); p75/p77/p79 empty or filtered |
| classification p60-64 | 1 lead (p60); p62 = dupe Sai Charan Veshala; p61/p63/p64 empty |
| detection p80-81 | 2 leads (p80, p81) |
| classification p65-66 | p65 = dupe Maryam Mahmoud; p66 empty |

## Leads inserted (all net-new, email-deduped against people.emails)

| First | Last | Email | Repo |
|---|---|---|---|
| Suhani | Yadav | Suhaniyadav1802@gmail.com | suhani-yadav04/Ocular-disease-recognization- |
| Ameya | Uppina | ameyauppina2003@gmail.com | Archangel0007/Diabetic_Retinopathy-UNET_StackedUNET |
| Mohamed | Adel | haamo7a@gmail.com | MohamedXAdel/Diabetic-Retinopathy-XAI-Detector |
| Summer | Whitlock | summer.whitlock3@gmail.com | SummerWhitlock3/Diabetic-Retinopathy-Image-Classification |
| Bernard | Abayowa | abayowbo@gmail.com | bernardab/dretinopathy |
| Yannick | Serge Obam | yannicksergeobam@gmail.com | obeshor/Diabetic-Retinopathy-Detection- |

DB IDs: 263236701–263236706.

## Skipped (email dupes)
- Sai Charan Veshala (saicharanveshala20@gmail.com) — already in DB
- Maryam Mahmoud (01119240526maryam@gmail.com) — already in DB

## Tags
`ARRAY['health','diabetes','blood-sugar']` (diabetic retinopathy = diabetes/blood-sugar complication).

## Notes
- Two-pass pattern used to stay within the 10 req/min search bucket: main pass consumes ~10 search calls, then sleep(65) to reset, then a small push for the next 2 pages.
- Yield continues to thin (8 raw → 6 net-new, 75% hit rate vs earlier runs' ~83%). Detection p82+, classification p67+ remaining. The vein is near exhaustion but still producing; recommend re-evaluating retirement after the next 1-2 runs.
