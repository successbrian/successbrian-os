# intently.co Las Vegas Deep Harvest — Cycle #478 (2026-08-20)

Third Las Vegas harvest. Cleared the #477 carry-forward reserve pool (5 fresh) +
opened the Chinese Medicine + Physiotherapist deep categories (5 fresh).

## Deployment (10 leads, #4602-#4611)

- 5 carry-forward reserve (confirmed fresh): Marcus High Society Massage (A),
  Spring Mountain Reflexology (B), Mobile Massage 2Go (B), In Room Massage (B),
  Nina Waldman Pilates/Life Coach (B).
- 5 fresh re-probe: Lok Acupuncture Clinic (A), Esther Tiferes Healthcare (A),
  Comprehensive Therapy Centers PT (B), Red Rock Chiropractic (B),
  Synergy Physical Therapy Henderson (B).

## CRITICAL DEDUP BUG — fixed this cycle

The #477 reserve-pool note re-listed 4 leads as "fresh/hold" that were ALREADY
deployed in #475:

| Lead | Actually deployed | Email |
|------|-------------------|-------|
| Susan Body In Balance | #4577 | susan@bodyinbalancelv.com |
| Kristie Insightful Alignment | #4578 | kristie@insightfulalignmentpilates.com |
| Haley Rtsu Nutrition | #4579 | haley@rutsunutrition.com |
| Dr. Jeff Robinson AZ Multicare | #4581 | drjeffrobinson@azmulticare.com |

These were NOT redeployed. **Lesson: grep by domain/email against DEPLOYED lines
(single-pipe `| NNNN |` rows) before trusting any reserve-pool note — reserve
notes can drift and re-list already-shipped leads.**

Also: the Las Vegas Chiropractor page (27 cards) was FULLY harvested in #474
(all 8 Grade A/B deployed #4562-#4571). A naive re-scrape of Chiropractor
returns 8 already-deployed leads. Do not redeploy.

## Yield map (Cycle #478 probe)

| Metro / Category | Cards | Fresh Grade A/B | Verdict |
|------------------|-------|-----------------|---------|
| Las Vegas / Chinese Medicine Services | 12 | 2 A (Lok, Esther) + 1 B (True Family Clinic) | 🟢 OPENED |
| Las Vegas / Physiotherapist | 22 | 3 B (CTC, Red Rock, Synergy) | 🟢 OPENED — many info@/frontdesk@/staff@ skip |
| Las Vegas / Osteopath | 24 | 0 fresh (info@/admin@ dominant) | 🔴 CATCH-ALL |
| Las Vegas / Reflexology Services | 42 | 0 new (reserve cleared; rest catch-all/marketing) | 🟡 THINNING |
| Las Vegas / Acupuncture Services | 8 | 0 (vet + dup sportsmassagelv) | 🔴 thin |
| Las Vegas / Personal Trainer | 6 | 0 (fit2youlv dup, rfpt Chicago 773) | 🔴 thin |
| Las Vegas / Massage Therapy | 15 | 0 new (rest deployed/catch-all) | 🟡 thinning |

## #479 targets (ordered)

1. Las Vegas Physiotherapist tail — re-probe for non-catch-all remainders.
2. Deploy held True Family Clinic (truefamilyclinic@gmail.com, Grade B).
3. Phoenix AZ / Scottsdale / Mesa expansion — fresh metros, zero deployment.
4. Psychology Today 77 reserves fallback (Saint Paul p14-16, Minneapolis p18-19,
   Bloomington p7).

## Reserve pool (carry to #479)

- truefamilyclinic@gmail.com (True Family Clinic, Oriental Medicine/Acupuncture,
  702-462-9258).
- majid.bashy@yahoo.com (Dr. Majid Bashy, Vein Clinic of Las Vegas — medical, hold).
