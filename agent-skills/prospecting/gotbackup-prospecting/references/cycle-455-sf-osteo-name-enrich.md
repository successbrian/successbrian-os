# Cycle #455 — SF Osteopath Name-Enrichment + Oakland Deep Tail + OC Chiro Reserve Deploy

Deployed 2026-08-17. 10 leads (#4372-#4381), 2,754 total, 99 straight cycles.

## What worked

- **SF osteopath reserve name-enriched.** Two reserve-only business-name
  emails were upgraded to name-verified Grade B by crawling their websites
  (curl + regex `Dr\.?\s+[A-Z][a-z]+\s+[A-Z][a-z]+`): truenorthioi.com →
  Dr. Bridget Stiegler; physiciansbackinstitutesf.com → Dr. Robert Minkowsky;
  easthillschiropractic.com → Dr. Doug Hankins (+ Dr. Mark Mangold).
- **OC chiro tail deployed.** Irvine (Dr. Gary Martin), Anaheim Hills (Dr.
  Doug Hankins), Long Beach (Clements) — first OC chiro reserve deployment.
- **Oakland deep tail continued.** Sequoia Healing, HM Facial, Morgan's
  Holistic Touch (acupuncture/massage/reflexology/trauma-massage).
- **LA osteopath tail (Beverly Hills) opened.** Victoria Des Brueres /
  French Touch LA.

## Name-enrichment technique (NEW — reusable)

When a reserve email is a business-name local-part (e.g.
`sequoiahealingclinicandspa@gmail.com`) with no personal name in the card
title, curl the business website and grep for a doctor/owner name:
`re.findall(r'Dr\.?\s+[A-Z][a-z]+\s+[A-Z][a-z]+', text)`. This upgrades weak
Grade B into name-verified Grade B. Cheap (one curl per site, ~1s each) and
yields the owner name for the "Name" column.

## Location-check pitfall EXTENDED — massage/reflexology cards too

The #454 osteopath contamination pitfall ALSO applies to massage/reflexology
category pages. `bodynsoulmt@aol.com` (Body & Soul Massage) appeared on the
`Long+Beach/Massage+Therapy` page, but its card title reads "30 West Park
Avenue, Long Beach, NY, USA" — an out-of-market NY business, NOT Long Beach
CA. **Rule: any card whose title carries a state/city that contradicts the
scraped metro (e.g. "Long Beach, NY" vs "Long Beach, CA") must be SKIPPED.**
Apply this to ALL category pages, not just osteopath.

## Grade A reserve now exhausted

All name@branded-domain Grade A cards in the current CA metro scrape set are
already deployed (hana@meltmassage.net, maggie@oaklandbodytherapy.com,
kodama@ohanaosteopathy.com, dr.jeana@chirofromtheheart.com, etc. — all
count=1 on deployed lines). Future cycles harvest name-verified + business-
name Grade B from the reserve pool, or wait for rotation to surface new
Grade A cards.

## Next (#456)

1. SF massage/chiro/pilates reserve deploy (name-enrich + deploy Buddha
   Bliss, Arbus, Enchanted, Quantum Integral, Ultimate Sports Medicine, SF
   Holistic Health, Balbon Chiro, SF Pilates Works, rebalanced SF)
2. OC/LB/SJ reserve deploy (Firm Hands, Belmont Shore Spa, Meridians, Body
   Centre, Zen Wellness, Insight Chiro, Berryessa Chiro, Gulnar Wellness)
3. SF/SJ re-rotation (SF massage/osteo/chiro + SJ chiro/reflexology)
4. Oakland re-scrape (Malai Thai reserve deploy)
5. Psychology Today fallback (77 reserves)
