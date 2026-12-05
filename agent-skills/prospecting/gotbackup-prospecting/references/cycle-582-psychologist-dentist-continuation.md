# Cycle #582 -- Psychologist + Dentist + Social Worker continuation

**Date:** 2026-08-25, Heartbeat #582 (deployed #5647-#5656: 4 psychologists + 4 dentists + 2 social workers). 226 straight cycles, 4,072 total.

## Deployment

- **fresno_search psychologists (4, Grade A full-name):** Tamika London (tamika7546@charter.net, first), Haide Medina (haidemedina16@yahoo.com, first+last, School), Karina Sanchez (karina.sanchez@insightbb.com, first+last, School), Shelley Stokes (shelley.0419.stokes@gmail.com, first+last, Clinical).
- **fresno_search dentists (4, Grade A full-name):** Alex Duong (alexduong@comcast.com, first+last, DDS), John Row (john.row@earthlink.net, first+last, DDS), Monika Nanchahal (monikananchahal@hotmail.com, first+last), Russell Wilson (russell.wilson@gmail.com, first+last, Visalia).
- **fresno_search social workers (2, Grade B first+li):** Katherine Wiles (katherinew243@gmail.com, first+last-initial), Rabia Qaiser (rabiaq16@gmail.com, first+last-initial, Madera).

## Fresh pool after #582 (from /tmp/gb_prospect_575.py, run fresh)

- fresno_search psychologists: 49 raw fresh -> ~45 remain (deploy 4). ~44 unique after Brad Lyons dedup (blyons@mailcity.com + bradlyons946@outlook.com). PRIMARY VEIN.
- fresno_search dentists: 58 raw fresh -> ~54 remain (deploy 4). ~48 unique after 6 same-person dedups (Ayman Ismail, Roger Webster, Mike Hsu, Jim Martinez, Kenneth Pierson, Jaime Tobon). CO-PRIMARY (largest).
- fresno_search social workers: 16 fresh -> ~14 remain (deploy 2). No same-person duplicates in this pool.
- fresno_search nurses/NPs: 2 remain, BOTH hold -- Ravneet Kaur (rkaur@myway.com, NP, non-whitelist domain) + Yang Yang (yang@ameritech.net, NP, generic single-token). No fresh RN. RN/NP tail effectively EXHAUSTED (deploy only if whitelist policy changes).
- fresno_search pharmacists: EXHAUSTED.
- nv_red_roster / co_dora_roster / ca_dre_roster: EXHAUSTED.
- AZ ADRE: ~5 clean remain (Amanda Brown, Andrew Brown, Danielle Leavitt, Alexandra Smith, Curtis Hill).

## Same-person multi-email duplicates still in pool (deploy each name ONCE)

- Psychologist: Brad Lyons (blyons@mailcity.com AND bradlyons946@outlook.com).
- Dentist: Ayman Ismail (aismail@comcast.net AND aismail@att.net), Roger Webster (rwebster@yahoo.com AND roger.webster@att.net), Mike Hsu (mike.hsu@hotmail.com AND mhsu1974@gmail.com), Jim Martinez (jimmartinez@ix.netcom.com AND jim.martinez@earthlink.net), Kenneth Pierson (kenneth.pierson@tivejo.com AND kennethp4035@aol.com), Jaime Tobon (jtobon@iwon.com AND jtobon@yahoo.com).

## Execution note

- Reused `/tmp/gb_prospect_575.py` verbatim as the discover script (dumps fresno_search for nurse/social-worker/psycholog/dentist, applies whitelist + reduced-local-part EQUALITY gate + dual-format dedup). Output grouped by profession.
- Deployed via SAFE-APPEND: `cp leads-found.md leads-found.md.bak.cycle582` + `patch` 2 header lines + `cat /tmp/gb_cycle582.md >>`. Verified 10 IDs #5647-#5656 each = 1 entry line, 10 emails = 1 occurrence each, 0 seven-pipe lines introduced, tail = new #582 generator line.
- Belt-and-suspenders cross-ref: all 10 full names returned 0 deployed-entry matches; "Katherine Wiles" and "Rabia Qaiser" appear ONLY in old cycle-summary reserve-pool text (NOT deployed entries) -- confirmed fresh via email grep = 1 each.
- First cycle using "first + last initial" wording for Grade B first+li matches (distinct from "first initial + last" for fi+last) to fix the pre-existing mislabel seen on #5636 Nancy Griffith.

## Next (#583)

1. **CONTINUE PSYCHOLOGIST VEIN** (~44 unique) primary, deploy 4-5.
2. **CONTINUE DENTIST VEIN** (~48 unique, largest) co-primary, deploy 3-4.
3. **CONTINUE SOCIAL WORKER VEIN** (~14) co-primary until drained.
4. **AZ/ADRE ROSTER** ~5 clean as optional filler.
5. **SEED NP VEIN** -- fresno_search nurse practitioner pool (~760 rows, occupation ILIKE '%nurse practitioner%') untapped; evaluate as future vertical (Ravneet Kaur + Yang Yang are NP, not RN).
