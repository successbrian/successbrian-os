# Health Scout — Aug 26 Retinopathy Page-Depth Run #6

**Verdict:** 10 net-new people / 10 emails from 12 raw (1 email dupe, 1 intra-batch dupe). 50 API calls.
DB: people 1121→1131, emails 1104→1114. `time.sleep(7)` throttle held — zero 403s.

**Vein:** diabetic-retinopathy page-depth (sort=stars) — continuing the last productive source.

| Page depth mined | Result |
|---|---|
| detection p70–74 | 7 leads (p71×2, p72×2, p73×2, p74×1); p70 empty |
| classification p55–59 | 5 leads (p55, p56×2, p57, p58); p59 empty |

## Leads inserted (all net-new, email-deduped against people.emails)

| First | Last | Email | Repo |
|---|---|---|---|
| Aryan | Singh | aryan.singhh02@gmail.com | AryanSinghh07/aptos2019-blindness-detection |
| Adarsh | Ravi | ravi.ad@husky.neu.edu | adarsh-ravi/BlindnessDetection |
| Anshuman | Dev | anshumandev1101@gmail.com | anshhh1101/optic-disc-detection |
| Jayant | Ghadge | 24m0312@iitb.ac.in | boomboomgaga/dr-dual-grading |
| Richie | Bui | richiebui@gmail.com | richiebui/APTOS |
| Ali | Murat Cevik | murat.cevik@bil.omu.edu.tr | deepMD-io/dr_scanner |
| Vanshika | Gupta | vanshikagupta99yhh@gmail.com | vanshigupta900/Diabetic-Retinopathy-classification-project |
| Siddhesh | Chavan | iamSiD.234@gmail.com | siddheshcn/diabetic-retinopathy-classification-binary |
| Ji-seon | Lee | dlwltjs05@gmail.com | js-lee05/Diabetic-retinopathy_diagnosis |
| Moeez | Bin Nadeem | moeez1280@gmail.com | Moeez192/Diabetic-Retinopathy-Binary-Classification |

## Skipped
- Archee Sinha (archeesinha05@gmail.com) — email dupe (already in DB)
- Ali Murat Çevik (Turkish Ç variant) — intra-batch dupe of Ali Murat Cevik (same email `murat.cevik@bil.omu.edu.tr`)

## Name normalizations applied
- "ji-seon lee" (all lowercase) → title-cased → Ji-seon Lee.

## Tags
`ARRAY['health','diabetes','blood-sugar']` (diabetic retinopathy = diabetes/blood-sugar complication).

## Pitfalls noted (reinforce existing rules)
- **Diacritic name variants** (Çevik vs Cevik) — same person, same email; git name differs only by Turkish Ç/C. Email-dedup catches it, name-based dedup would NOT. Concrete example of why the "dedup by EMAIL, never by name" rule is mandatory.
- **Lowercase git author names recur** — run #5 had "Aditi jain", this run "ji-seon lee". Title-case first/last before insert.

## Next run pointers (applied to script)
- detection p75–79
- classification p60–64
