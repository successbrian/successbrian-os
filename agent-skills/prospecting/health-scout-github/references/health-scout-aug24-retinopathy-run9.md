# Health Scout — Aug 24 Retinopathy Page-Depth Run #9

**Verdict:** 11 net-new people / 11 emails from 12 raw (1 email dupe). 38 API calls.
DB: people 1145→1156, emails 1151→1162. `time.sleep(7)` throttle held — zero 403s.

**Vein:** diabetic-retinopathy page-depth (sort=stars) — the last productive source, still yielding.

| Page depth mined | Result |
|---|---|
| detection p87–91 | 8 leads (p87×1, p88×2, p89×2, p90×1, p91×2) — ALL pages yielded |
| classification p72–76 | 3 leads (p72×2, p76×1); p73–75 empty |

## Leads inserted (11 net-new, email-deduped against people.emails)

| First | Last | Email | Repo |
|---|---|---|---|
| Bhavesh | Kumar | bhawishdhanjanii@gmail.com | bhawishdhanjani/DiabeticRetinopathyDetection |
| Aman | Rana | arana@wpi.edu | motatoes/DiabeticRetinopathyDetection |
| Shiping | Li | shipingli@berkeley.edu | PINGGEZI/DiabeticRetinopathyDetection |
| Rimo | Bhuiyan | bhuiyanrimo3@gmail.com | Rimo740/DiabeticRetinopathyDetection- |
| Eloy | Serrudo Careaga | ricardo_serrudo@hotmail.com | EloySerrudo/BlindnessDetection-DiabeticRetinopathy |
| Mary-Brenda | Akoda | marybrendaakoda@gmail.com | Mary-Brenda/DiabeticRetinopathyDetection |
| Shivaprasad | Gangishetty | gangishettishivaprasad9@gmail.com | Shivaprasad544/Diebetic-Retinopathy-Detection |
| Disha | Shekar | disha.shekar4@gmail.com | DishaShekar/DiabeticRetinopathyDetection |
| Nandini | Bansal | nandinib1811@gmail.com | nandinib1999/aptos19-diabetic-retinopathy |
| Mariam | Madata | mariammadata98@gmail.com | mariam-madata/diabetic-retinopathy-detection |
| Jieming | You | jieming.you@gmail.com | jiemingyou/EfficientNet-Diabetic-Retinopathy |

DB IDs: 263364510–263364520.

## Name normalizations applied
- `Gangishetty Shivaprasad` (surname-first Telugu convention) → western order `Shivaprasad Gangishetty` (repo owner `Shivaprasad544` + email local-part `gangishettishivaprasad9` both confirm given=Shivaprasad, surname=Gangishetty).
- `Eloy Ricardo Serrudo Careaga` → first=`Eloy`, last=`Serrudo Careaga` (drop middle name `Ricardo`; Bolivian double-surname `Serrudo Careaga`).
- `Mariam Khamis Madata` → first=`Mariam`, last=`Madata` (drop patronymic `Khamis`; email local-part `mariammadata` confirms Madata surname).

## Skipped
- `Paul Johnson` (paul@paulrjohnson.net) — email dupe from run #8 (Paulj1989/diabetic-ice-cream).

## Pitfalls noted
- **Detection tail is NOT dead:** run #8 flagged "detection p84-86 empty, may drop." Run #9 p87-91 produced 8 leads across ALL 5 pages — the earlier empty pages (p84-86) were a local gap, not the end of the vein. Keep detection in rotation; only drop after 3 consecutive zero-lead pages.
- **Surname-first Telugu names:** same class as the Russian/CIS pitfall from run #8. `Gangishetty Shivaprasad` is surname-given order. Cross-check repo-owner username + email local-part to confirm given-vs-surname before normalizing.
- **Classification is thinning (3 leads / 5 pages)** while detection stays rich (8 leads / 5 pages). Next run still mines both; monitor classification p77+ for a drop signal.

## Tags
`ARRAY['health','diabetes','blood-sugar']`.

## Next run pointers (applied to script)
- detection p92–96
- classification p77–81
