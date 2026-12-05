# intently.co Mountain West Expansion + Glendale Contamination — Cycle #484 (2026-08-20)

First cycle to open the Mountain West beyond AZ/NV. Three new metros opened:
Salt Lake City UT, Denver CO, Albuquerque NM. Deployed the held Lisa Schrempp
(Scottsdale AZ).

## Deployment (10 leads, #4662-#4671)

- Salt Lake City UT (4 Grade A): drbrown@creeksidechiro.net (Creekside Chiro),
  jenny@saltcitybodyworks.com (Salt City Somatics), paul@utahfitnessinstitute.com
  (Utah Fitness Institute), ariane@deeptissuehealing.com (Deep Tissue Healing).
- Denver CO (2 Grade A): marty@pushgym.com (Push Gym), gregg@urbanpump.com
  (Urban Pump).
- Albuquerque NM (2 Grade B): abqneck@hotmail.com (ABQ Neck & Back),
  bluorchidabq@gmail.com (Blue Orchid Massage).
- Chandler AZ (1 Grade B): chandlerchiroclinic@gmail.com (Chandler Chiro Clinic).
- Lisa Schrempp (1 Grade B): lisaschrempp@aol.com -- Scottsdale AZ, deployed on
  the intently.co listing descriptor "Retreats, Wellness, Ayurveda, Yoga Classes
  Scottsdale" (lisaschrempp.com still returns HTTP 202 JS-challenge, not 403 now).

## Yield map (Cycle #484 probe)

| Metro / Category | Cards | Fresh Grade A/B | Verdict |
|------------------|-------|-----------------|---------|
| Salt Lake City / Chiropractor | 28 | 1 A (Creekside) + several B held | RICH -- open tail next |
| Salt Lake City / Massage | 35 | 2 A (Salt City Somatics, Deep Tissue Healing) + B held | RICH |
| Salt Lake City / Personal Trainer | 7 | 1 A (Utah Fitness Institute) | GOOD |
| Denver / Personal Trainer | 13 | 2 A (Push Gym, Urban Pump) + B held | GOOD |
| Denver / Chiropractor | 4 | 0 clean (tribecrative.co = agency) | THIN |
| Denver / Massage | 6 | 1 B (standleylakemassage) held | THIN |
| Albuquerque / Chiropractor | 6 | 2 B (abqneck, marrichchiro) | GOOD |
| Albuquerque / Massage | 10 | 3 B (bluorchidabq, indigo, tranquilescape) | GOOD |
| Albuquerque / Personal Trainer | 11 | 1 B (legionirongym) | THIN |
| Chandler / Chiropractor | 10 | 1 B (Chandler Chiro Clinic) | TAIL |
| Glendale / Chiropractor+Massage+PT | 26 | 2 B (Arrowhead 623, Lionhart 480) | CONTAMINATED |
| Tempe / all | -- | FETCH FAILED (transient) | RETRY #485 |

## CRITICAL LESSON — Glendale AZ page is a contamination minefield

The Glendale intently.co page mixes Glendale AZ (623/480/602 area codes) with
Glendale CA (818) and Glendale Heights IL (630). Only deploy Glendale leads with
623/480/602 area codes. This cycle dropped (again):
- drbog@bmchiro.com (Boghossian & Martikian) -- Glendale CA 818 (was also dropped in #481)
- drhuyvaert@yahoo.com (Glendale Heights IL 630)
- maria@msmassages.com / startlifechiro@gmail.com / myspapura@gmail.com / selfcare101la@gmail.com (all Glendale CA/LA)
- precision1113@gmail.com (ambiguous Glendale, dropped again)
- glendale@denverymca.org (Denver CO YMCA, wrong metro)

## Area-code verification guide (deploy only these)

- AZ: 480 / 520 / 602 / 623 / 928 (928 = northern AZ, confirm metro)
- UT: 801 / 385 / 435
- CO: 303 / 720 / 719 / 970
- NM: 505 / 575
- NV: 702 / 725
- Glendale CA = 818/323/626; Glendale Heights IL = 630 -- SKIP both

## #485 targets (ordered)

1. SLC TAIL -- deploy held B (bluebirdchiro, greatbasin, matrixxlmt, dralexiswien,
   drvanslooten, healingoasisutah, saltlakeglow, sugarhousebodyworkcollective,
   massageartistryutah, yunsmassageutah, bluewaterbodywork) + re-probe SLC
   Acupuncture/Osteopath/Pilates.
2. DENVER + ALBUQUERQUE TAIL -- deploy held (anpichurko, standleylakemassage,
   bohanpttraining, marrichchiro, atchleychiropractic, indigohealingmassagebyjosh,
   tranquilescape.lmt7400, legionirongym).
3. TEMPE RETRY -- chiro/massage/PT/acupuncture (transient fetch fail).
4. ARROWHEAD + LIONHART -- the two verified Glendale AZ Grade B (623/480).
5. Psychology Today 77 reserves fallback (Saint Paul p14-16, Minneapolis p18-19,
   Bloomington p7).
