# Cycle #590 -- Psychologist + Dentist continuation, geography expanded (Madera/Hanford/Tulare)

**Date:** 2026-08-25, Heartbeat #590 (deployed #5727-#5736: 5 psychologists + 5 dentists). 234 straight cycles, 4,152 total.

## Deployment

- **fresno_search psychologists (5, 3 Grade A full-name + 2 Grade B fi+last):** Ashley Gonzales (ashley.gonzales@juno.com, first+last, Visalia), Lance Zimmerman (lancezimmerman@snet.net, first+last, Visalia), Juan Carrasco (juan.carrasco@excite.com, first+last, Tulare), Manuel Garcia (mgarcia5@stx.rr.com, fi+last, School, Fresno), Laura Hernandez (lhernandez@mailcity.com, fi+last, Ph.D., Fresno).
- **fresno_search dentists (5, 1 Grade A + 4 Grade B fi+last):** Crystal Nassar (cnassar33014@gmail.com, fi+last, Madera), Eddie Kuo (eddie612@hotmail.com, first, Visalia), Brandon Sierra (bsierra2@gmail.com, fi+last, Visalia), Simon Yanez (syanez75@yahoo.com, fi+last, Hanford), Jaime Tobon (jtobon@yahoo.com, fi+last, Tulare).

## Fresh pool after #590 (from /tmp/gb_prospect_575.py)

- fresno_search psychologists: 14 fresh -> ~9 remain (deploy 5).
- fresno_search dentists: 19 unique -> ~14 unique remain (deploy 5; 13 Fresno + 1 Madera Brandon Smith).
- fresno_search social workers: 4 remain (Carolyn Gibson, Angelica Rios, Lucia Ochoa, David Soto) -- reopened tail.
- fresno_search nurses/NPs: 2 remain, HOLD (Ravneet Kaur rkaur@myway.com, Yang Yang yang@ameritech.net).
- fresno_search pharmacists: EXHAUSTED.
- nv_red_roster / co_dora_roster / ca_dre_roster: EXHAUSTED.
- AZ ADRE: ~5 clean remain (Amanda Brown, Andrew Brown, Danielle Leavitt, Alexandra Smith, Curtis Hill).

## Same-person multi-email duplicates (deploy each name ONCE)

- Dentist: Jaime Tobon (jtobon@iwon.com Fresno AND jtobon@yahoo.com Tulare -- deployed Tulare; Fresno row is same person).

## Execution note

- Reused /tmp/gb_prospect_575.py verbatim as discover (dumps fresno_search for nurse/social-worker/psycholog/dentist, whitelist + reduced-local-part EQUALITY gate + dual-format dedup).
- Deployed via SAFE-APPEND: cp leads-found.md leads-found.md.bak.cycle590 + write_file /tmp/gb_cycle590.md + cat >> + patch 2 header lines. Verified 10 IDs #5727-#5736 each = 1 entry line, 10 emails = 1 entry-row occurrence each, 0 seven-pipe lead entries, tail = new #590 generator line.
- Belt-and-suspenders cross-ref: all 10 full names (bold deployed-entry regex) + 10 emails returned 0 before deploy.
- Dentist geography expanded: first Madera (Crystal Nassar), Hanford (Simon Yanez), and Tulare (Jaime Tobon) deployments.

## Next (#591)

1. CONTINUE PSYCHOLOGIST VEIN (~9) primary, deploy 4-5.
2. CONTINUE DENTIST VEIN (~14 unique) co-primary, deploy 4-5 (Fresno tail + Madera Brandon Smith).
3. SOCIAL WORKER TAIL (4) as filler.
4. AZ/ADRE ROSTER ~5 clean as optional filler.
5. NURSE PRACTITIONER TAIL (2 HOLD) as last-resort filler.
