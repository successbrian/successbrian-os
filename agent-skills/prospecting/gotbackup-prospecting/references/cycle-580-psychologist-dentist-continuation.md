# Cycle #580 -- Psychologist + Dentist + Social Worker + Nurse continuation

**Date:** 2026-08-25, Heartbeat #580 (deployed #5627-#5636: 4 psychologists + 3 dentists + 2 social workers + 1 nurse). 224 straight cycles, 4,052 total.

## Deployment

- **fresno_search psychologists (4, Grade A full-name):** Melissa Malave (melissamalave@sbcglobal.net, first+last), Efrat Mazin (efratmazin@yahoo.com, first+last, Psy.D.), Brady Bates (bradybates@yahoo.com, first+last, Madera), Isaac Evans (isaacevans@aol.com, first+last, Visalia).
- **fresno_search dentists (3, Grade A full-name):** Theodore Falk (falk.theodore@aol.com, last+first, D.D.S.), Jason Chen (jason.chen@attbi.com, first+last, DDS), Timothy Kim (timothykim@email.com, first+last, Hanford).
- **fresno_search social workers (2, Grade A first-name):** Lori Cluff (23lori23@gmail.com, first), Eugenie Baranoff (eugenie1@aol.com, first, Madera).
- **fresno_search nurses (1, Grade B fi+last):** Nancy Griffith (nancyg@worldnet.att.net, first+li, RN).

## Fresh pool after #580 (from /tmp/gb_prospect_575.py, run fresh)

- fresno_search psychologists: 58 fresh -> ~54 remain (deploy 4). PRIMARY VEIN.
- fresno_search dentists: 66 fresh -> ~63 remain (deploy 3). CO-PRIMARY (largest pool).
- fresno_search social workers: 21 fresh -> ~19 remain (deploy 2). Grade A/B mix.
- fresno_search nurses: 3 fresh -> ~2 remain (deploy 1). Tail: Ravneet Kaur (rkaur@myway.com, deployable) + Yang Yang (yang@ameritech.net, HOLD -- single-token generic).
- fresno_search pharmacists: EXHAUSTED.
- nv_red_roster / co_dora_roster / ca_dre_roster: EXHAUSTED.
- AZ ADRE: ~5 clean remain (Amanda Brown, Andrew Brown, Danielle Leavitt, Alexandra Smith, Curtis Hill).

## Same-person multi-email duplicates still in pool (deploy each name ONCE)

- Psychologist: Brad Lyons (blyons@mailcity.com AND bradlyons946@outlook.com), Brandon Foster (brandon.foster@aol.com AND bfoster2004@ptd.net).
- Social worker: Scott Hollander (shollander@netzero.net AND shollander@charter.net).
- Dentist (many): Mark Cave, Ayman Ismail (aismail@comcast.net AND aismail@att.net), Roger Webster (rwebster@yahoo.com AND roger.webster@att.net), Mariya Grigoryan (mariya.grigoryan@aol.com AND mariya2005@yahoo.com), Mike Hsu (mike.hsu@hotmail.com AND mhsu1974@gmail.com), Jim Martinez (jimmartinez@ix.netcom.com AND jim.martinez@earthlink.net), Kenneth Pierson (kenneth.pierson@tivejo.com AND kennethp4035@aol.com), Jaime Tobon (jtobon@iwon.com AND jtobon@yahoo.com).

## Execution note

- Reused `/tmp/gb_prospect_575.py` verbatim as the discover script (dumps fresno_search for nurse/social-worker/psycholog/dentist, applies whitelist + EQUALITY gate + dual-format dedup). Output grouped by profession.
- Deployed via SAFE-APPEND: `cp leads-found.md leads-found.md.bak.cycle580` + `patch` 2 header lines + `cat /tmp/gb_cycle580.md >>`. Verified 10 IDs #5627-#5636 each = 1 entry line, 10 emails = 1 occurrence each, 7-pipe hygiene = 0, tail = new #580 generator line.
- Belt-and-suspenders cross-ref on names: "Jason Chen", "Lori Cluff", "Eugenie Baranoff", "Nancy Griffith" all flagged by naive `first.*last` grep but were FALSE POSITIVES -- they appear only in old cycle-summary "remain (incl. ...)" reserve-pool text, NOT as deployed entries. All 10 emails confirmed 0 occurrences in file = FRESH. Nancy Griffith is distinct from N.K. Griffith (#2661 Glenn Memorial church staff) and "Griffiths" (#2399 FL real estate).

## Next (#581)

1. **CONTINUE PSYCHOLOGIST VEIN** (~54) primary, deploy 4-5.
2. **CONTINUE DENTIST VEIN** (~63, largest) co-primary, deploy 3-4.
3. **CONTINUE SOCIAL WORKER VEIN** (~19) co-primary.
4. **DRAIN NURSE TAIL** (~2: Ravneet Kaur deployable, Yang Yang=hold) as filler.
5. **AZ/ADRE ROSTER** ~5 clean as optional filler.
