# Health Scout — Aug 24 Retinopathy Page-Depth Run #8

**Verdict:** 8 net-new people / 8 emails from 8 raw (0 dupes). 50 API calls.
DB: people 1137→1145, emails 1120→1128. `time.sleep(7)` throttle held — zero 403s.

**Vein:** diabetic-retinopathy page-depth (sort=stars) — continuing the last productive source.

| Page depth mined | Result |
|---|---|
| detection p82–86 | 2 leads (p82, p83); p84–86 empty |
| classification p67–71 | 6 leads (p67×1, p68×2, p70×1, p71×2); p69 empty |

## Leads inserted (all net-new, email-deduped against people.emails)

| First | Last | Email | Repo |
|---|---|---|---|
| Artyom | Mikhaylov | simplerick@yandex.ru | fujinara/blindness_detection |
| Aditi | Agarwal | aditiagarwal119@gmail.com | lazyadt/BTP-DR |
| Opoku | Hayford | hayfordopoku785@gmail.com | SBuiLd-tech/diabetic-retinopathy-ai |
| Aliyu | Ahmad | bnahmad83@gmail.com | LPMatrix/DIABETIC-RETINOPATHY-CLASSIFICATION-USING-TENSORFLOW-2.0 |
| Sanusi | Mubaraq | mubaraqsanusi908@gmail.com | LPMatrix/DIABETIC-RETINOPATHY-CLASSIFICATION-USING-TENSORFLOW-2.0 |
| Trevor | Zimmerman | trevor.zimmerman.engineer@gmail.com | trevorzimmerman/diabetic-retinopathy-classifier |
| Paul | Johnson | paul@paulrjohnson.net | Paulj1989/diabetic-ice-cream |
| Swarali | Kulkarni | swarali29kulkarni@gmail.com | swarali29kulkarni-cpuS/diabetic-retinopathy-detection |

## Name normalizations applied
- `Mikhaylov Artyom` (surname-first Russian) → western order `Artyom Mikhaylov`.
- `aliyu ahmad` (all lowercase) → title-cased → `Aliyu Ahmad`.

## Skipped
- None — 0 email dupes this run (unusual; recent runs averaged 1–2 dupes).

## Pitfalls noted
- **Surname-first git author names (Russian/CIS convention):** `Mikhaylov Artyom` splits to first=`Mikhaylov`, last=`Artyom`. "Artyom" is unambiguously a given name and "Mikhaylov" a surname — normalize to western order manually. Email local-part `SimpleRick` is a handle but the Yandex address is deliverable; keep per pipeline-throughput doctrine (MSV/holehe enrich).
- **Two distinct leads from one repo (LPMatrix/...):** `aliyu ahmad` + `Sanusi Mubaraq` both commit to the same repo with different emails — legitimately separate people, do not intra-batch dedup by repo.
- **Detection tail thinning:** p84–86 returned zero leads (empty or all filtered). Classification still yields (6 of 8). If detection p87–91 returns 0, drop detection from the rotation and keep classification only.

## Tags
`ARRAY['health','diabetes','blood-sugar']` (diabetic retinopathy = diabetes/blood-sugar complication).

## Next run pointers (applied to script)
- detection p87–91
- classification p72–76
