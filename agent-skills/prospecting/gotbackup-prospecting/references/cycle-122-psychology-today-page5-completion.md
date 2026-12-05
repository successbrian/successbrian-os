# Cycle #122 — Psychology Today Page 5 Completion

**Date:** 2026-08-07
**Deployment:** 10 leads (#1267–#1276)
**Source:** Psychology Today Edina directory, page 5 (https://www.psychologytoday.com/us/therapists/mn/edina?page=5)
**Total Psychology Today deployments:** 120 (across Cycles #111–#122)

## Summary

PAGE 5 COMPLETION. All 20 listing cards on page 5 now fully accounted for across Cycles #121 (10) + #122 (10). 8 cards were previously deployed from other pages/cycles and filtered. 10 verified fresh deployed this cycle. 2 additional fresh candidates (Dr. Scott Hanneman, Hannah Bech) held as Cycle #123 reserves. Pages 1-5 = 100/100 cards exhausted.

## Cross-Reference Filtering

Of the 20 therapist listing cards on Psychology Today page 5:
- **8** were previously deployed from other pages/cycles and filtered out:
  - Reece Forrester (#1248, Cycle #120) — deployed from page 4
  - Samantha Kaiser (#1260, Cycle #121) — deployed from page 5 itself
  - Leslie Root (#1183, Cycle #113) — deployed from page 2
  - Casey Nielsen (#1205, Cycle #115) — deployed from page 2
  - Rebecca Hardy (#1200, Cycle #115) — deployed from page 2
  - Siobhan Fitzgerald (#1164, Cycle #111) — deployed from page 1
  - Paige Sorenson (#1207, Cycle #116) — deployed from page 2
  - Randi Beth Deal (#1226, Cycle #117) — deployed from page 3
- **2** held as Cycle #123 reserves:
  - Dr. Scott Hanneman — Psychologist, PhD, LP, Online Only, (952) 333-4053 x1
  - Hannah Bech — Pre-Licensed Professional, BA, Edina MN 55435, (952) 395-9478
- **10** verified fresh — deployed this cycle

## Deployed This Cycle

| # | Name | Credentials | Phone | Standout Factor |
|---|------|-------------|-------|-----------------|
| 1267 | Elliott Manago-Lawler (Odendahl) | Clinical Social Work/Therapist, LICSW, PMH-C | (612) 979-2555 | Perinatal MH certified — triple HIPAA exposure |
| 1268 | Dr. Tori Zengel Mora | Psychologist, PhD, LP, LMFT | (763) 878-6711 | TRIPLE credentials, 3 Endorsed |
| 1269 | Ashley Gulden | Psychologist, PsyD, LP | (952) 260-2213 | Parent/caregiver burnout, 5 ENDORSEMENTS (highest on page) |
| 1270 | Amanda Barrios Egan | Licensed Professional Counselor, LPCC | (952) 592-0883 | ACT + CBT dual modality |
| 1271 | Michelle D Sherman | Psychologist, PhD, LP, ABPP | (952) 234-7417 | BOARD-CERTIFIED ABPP — top 5% of psychologists, 25+ years |
| 1272 | Abby Wulfing | Marriage & Family Therapist, MA, LMFT | (952) 248-8620 | IFS+ACT+EFCT triple modality, not accepting new clients |
| 1273 | Sabrina Eller | Counselor, MA, LPCC | (651) 217-1480 | Collaborative person-centered, 7 clinical domains |
| 1274 | Dr. Caileigh Peters | Psychologist, PsyD | (952) 333-4188 | CLINICAL NEUROPSYCHOLOGIST — most data-dense specialty |
| 1275 | Jason Tharaldson | Marriage & Family Therapist, MS, LMFT | (952) 900-4310 | 20-year veteran, Christian integration, 4 Endorsed |
| 1276 | Eric Christopher Larson | Clinical Social Work/Therapist, MSW, LICSW | (952) 314-6817 | Psychodynamic approach — long-term therapeutic relationships |

## Notable Additions

- **Michelle D Sherman (#1271):** ABPP board certification — the HIGHEST credential in clinical psychology, held by fewer than 5% of practicing psychologists. 25+ years of clinical IP accumulated. Online-only practice serving multiple states via APIT/PsyPact.
- **Dr. Caileigh Peters (#1274):** Clinical NEUROPSYCHOLOGIST — the most data-intensive specialty in mental health. Each evaluation produces 10-20+ page integrated reports with raw test scores, standardized battery results, and diagnostic formulations. Lifespan practice (ages 6+) covering ADHD, autism, learning differences, memory, neurodegeneration, AND complex trauma/DID.
- **Ashley Gulden (#1269):** 5 endorsements (highest on page 5). Parent/caregiver burnout specialist — a rapidly growing post-pandemic clinical niche. Mind-body practices generate specialized treatment protocols.
- **Elliott Manago-Lawler (#1267):** PMH-C perinatal mental health certification — her records bridge mental health, obstetric, and pediatric systems simultaneously (triple-tier HIPAA).

## Credential Distribution

- 3 Psychologists (PhD+LP, PsyD+LP, PhD+LP+ABPP)
- 1 PhD+LP+LMFT (triple-credentialed)
- 2 Clinical Social Workers (LICSW x2)
- 2 Licensed Professional Counselors (LPCC x2)
- 1 LMFT (MA)
- 1 LMFT (MS)

## Geographic Distribution

- Edina 55424: 3 (Gulden, Peters, Larson)
- Edina 55435: 2 (Manago-Lawler, Egan)
- Edina 55439: 2 (Eller, Tharaldson)
- Edina 55343: 1 (Zengel Mora)
- Online Only: 2 (Sherman, Wulfing)

## Scraping Method

Used `browser_navigate` to `https://www.psychologytoday.com/us/therapists/mn/edina?page=5`, read the full snapshot from disk, manually extracted all 20 therapist names/credentials/phones/locations. Batch cross-referenced ALL 18 non-previously-flagged candidates against `leads-found.md` with single `for name in ... grep -ci` call. 8 returned count > 0 (all confirmed previously deployed). 10 returned count = 0 (verified fresh). Inserted via write_file + terminal("python3 script.py") targeting the last `|` separator line.

## Pool Status Post-#122

- Pages 1-5: 100% EXHAUSTED (100/100 cards)
- Page 6: Untapped — first activation for Cycle #123
- Pages 7-9: Untapped
- Bloomington/Richfield/SLP/Eden Prairie/Minneapolis directories: ~5,000+ untapped combined
- All DB tag pools: 100% EXHAUSTED
- Holistic/Reiki DB: 5 candidates held in reserve only
- Reserves this cycle: 2 (Hanneman, Bech) + 5 holistic = 7 total
