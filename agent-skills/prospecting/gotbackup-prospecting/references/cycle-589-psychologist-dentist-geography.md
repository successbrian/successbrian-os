# Cycle #589 -- Psychologist + Dentist continuation, geography expanded

**Date:** 2026-08-25, Heartbeat #589 (deployed #5717-#5726: 5 psychologists + 5 dentists). 233 straight cycles, 4,142 total.

## Deployment

- **fresno_search psychologists (5, Grade A full-name):** Patricia Small (patricia.small@alltel.net, first+last, School), Elizabeth Gates (elizabethgates@wmconnect.com, first+last, PhD), Cynthia McKenzie (3cynthiamckenzie@yahoo.com, first+last, Psy.D.), Aaron Perkins (aaron.perkins@onebox.com, first+last, Ph.D.), Randall Robinson (randall.robinson@mailcity.com, first+last, Clovis).
- **fresno_search dentists (5, Grade A):** Jim Martinez (jimmartinez@ix.netcom.com, first+last, DDS), Mohamed Saleh (mohamed.saleh@earthlink.net, first+last), Kenneth Pierson (kenneth.pierson@tivejo.com, first+last, DDS MPH), Roger Webster (roger.webster@att.net, first+last, Clovis), Ken Wong (wongken911@hotmail.com, last+first, Visalia).

## Fresh pool after #589 (from /tmp/gb_prospect_575.py)

- fresno_search psychologists: 19 fresh -> ~14 remain (deploy 5).
- fresno_search dentists: 28 rows -> ~19 unique remain (deploy 5; 4 same-person dup rows).
- fresno_search social workers: 4 remain (Carolyn Gibson, Angelica Rios, Lucia Ochoa, David Soto) -- reopened tail.
- fresno_search nurses/NPs: 2 remain, HOLD (Ravneet Kaur rkaur@myway.com, Yang Yang yang@ameritech.net).
- fresno_search pharmacists: EXHAUSTED.
- nv_red_roster / co_dora_roster / ca_dre_roster: EXHAUSTED.
- AZ ADRE: ~5 clean remain (Amanda Brown, Andrew Brown, Danielle Leavitt, Alexandra Smith, Curtis Hill).

## Same-person multi-email duplicates still in pool (deploy each name ONCE)

- Dentist: Roger Webster (rwebster@yahoo.com Fresno AND roger.webster@att.net Clovis -- deployed Clovis), Jim Martinez (jimmartinez@ix.netcom.com Fresno AND jim.martinez@earthlink.net Visalia -- deployed Fresno), Kenneth Pierson (kenneth.pierson@tivejo.com Fresno AND kennethp4035@aol.com Tulare -- deployed Fresno), Jaime Tobon (jtobon@iwon.com Fresno AND jtobon@yahoo.com Tulare -- NOT deployed).

## Execution note

- Reused /tmp/gb_prospect_575.py verbatim as discover (dumps fresno_search for nurse/social-worker/psycholog/dentist, whitelist + reduced-local-part EQUALITY gate + dual-format dedup).
- Deployed via SAFE-APPEND: cp leads-found.md leads-found.md.bak.cycle589 + patch 2 header lines + write_file /tmp/gb_cycle589.md + cat >>. Verified 10 IDs #5717-#5726 each = 1 entry line, 10 emails = 1 entry-row occurrence each, 0 seven-pipe lead entries, tail = new #589 generator line.
- Belt-and-suspenders cross-ref: all 10 full names + 10 emails returned 0 before deploy.
- Dentist geography expanded: first Clovis (Roger Webster) and Visalia (Ken Wong) dentist deployments.

## Next (#590)

1. CONTINUE PSYCHOLOGIST VEIN (~14) primary, deploy 4-5.
2. CONTINUE DENTIST VEIN (~19 unique) co-primary, deploy 4-5.
3. EXPAND DENTIST GEOGRAPHY: Madera (Crystal Nassar), Visalia (Eddie Kuo, Brandon Sierra), Hanford (Simon Yanez), Tulare (Jaime Tobon).
4. SOCIAL WORKER TAIL (4) as filler.
5. AZ/ADRE ROSTER ~5 clean as optional filler.
