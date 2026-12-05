# Cycle #579 -- Psychologist + Dentist + Social Worker + Nurse continuation

**Date:** 2026-08-25, Heartbeat #579 (deployed #5617-#5626: 4 psychologists + 3 dentists + 2 social workers + 1 nurse). 223 straight cycles, 4,042 total.

## Deployment

- **fresno_search psychologists (4, Grade A full-name):** Danielle Higuera (daniellehiguera11@gmail.com, first+last), Thomas Shaffer (thomasshaffer@erols.com, first+last, Clinical), Selina Barnett (selina.barnett@yahoo.com, first+last, PhD), Bianca Cota (bianca.cota@hotmail.com, first+last, Hanford).
- **fresno_search dentists (3, Grade A full-name):** Sukhjit Gill (sukhjit.gill@yahoo.com, first+last), Pooja Mehta (pooja_mehta28@hotmail.com, first+last, DMD), Alisa Martin (alisamartin30@yahoo.com, first+last, Tulare).
- **fresno_search social workers (2, Grade B fi+last):** Laura Cervantes (lcervantes@attbi.com, Clinical), Diana Marin (dmarin@ivillage.com, Clinical).
- **fresno_search nurses (1, Grade B fi+last):** Rajinder Kaur (rkaur38357@aol.com, NP). Avoid "Yang Yang (yang@ameritech.net)" -- single-token generic, hold.

## Fresh pool after #579 (from /tmp/gb_prospect_575.py, run fresh)

- fresno_search psychologists: 62 fresh -> ~58 remain (deploy 4). PRIMARY VEIN.
- fresno_search dentists: 69 fresh -> ~66 remain (deploy 3). CO-PRIMARY (largest pool).
- fresno_search social workers: 23 fresh -> ~21 remain (deploy 2). All Grade B fi+last/first+li.
- fresno_search nurses: 4 fresh -> ~3 remain (deploy 1). Tail (Rajinder Kaur, Ravneet Kaur, Nancy Griffith + Yang Yang=hold).
- fresno_search pharmacists: EXHAUSTED.
- nv_red_roster / co_dora_roster / ca_dre_roster: EXHAUSTED.
- AZ ADRE: ~5 clean remain (Amanda Brown, Andrew Brown, Danielle Leavitt, Alexandra Smith, Curtis Hill).

## Same-person multi-email duplicates still in pool (deploy each name ONCE)

- Psychologist: Brad Lyons (blyons@mailcity.com AND bradlyons946@outlook.com), Brandon Foster (brandon.foster@aol.com AND bfoster2004@ptd.net).
- Social worker: Scott Hollander (shollander@netzero.net AND shollander@charter.net).
- Dentist (many): Mark Cave, Ayman Ismail (aismail@comcast.net AND aismail@att.net), Roger Webster (rwebster@yahoo.com AND roger.webster@att.net), Mariya Grigoryan (mariya.grigoryan@aol.com AND mariya2005@yahoo.com), Mike Hsu (mike.hsu@hotmail.com AND mhsu1974@gmail.com), Jim Martinez (jimmartinez@ix.netcom.com AND jim.martinez@earthlink.net), Kenneth Pierson (kenneth.pierson@tivejo.com AND kennethp4035@aol.com), Jaime Tobon (jtobon@iwon.com AND jtobon@yahoo.com).

## Execution note

- Reused `/tmp/gb_prospect_575.py` verbatim as the discover script (dumps fresno_search for nurse/social-worker/psycholog/dentist, applies whitelist + EQUALITY gate + dual-format dedup). Output grouped by profession.
- Deployed via SAFE-APPEND: `cp leads-found.md leads-found.md.bak.cycle579` + `patch` 2 header lines + `cat /tmp/gb_cycle579.md >>`. Verified 10 IDs #5617-#5626 each = 1 entry line, 10 emails = 1 occurrence each, 7-pipe hygiene = 0, tail = new #579 generator line.
- Belt-and-suspenders cross-ref on names caught pre-existing (non-duplicate) last-name hits: "Shaffer" -> Elena Louise Shaffer #3605 (LPCC, different person); "Barnett" -> Jessica Barnett #3258 (chiropractor) + "THE BARNETT GROUP" company name #2416. All my candidates are distinct people.

## Next (#580)

1. **CONTINUE PSYCHOLOGIST VEIN** (~58) primary, deploy 4-5.
2. **CONTINUE DENTIST VEIN** (~66, largest) co-primary, deploy 3-4.
3. **CONTINUE SOCIAL WORKER VEIN** (~21) co-primary.
4. **DRAIN NURSE TAIL** (~3) as filler.
5. **AZ/ADRE ROSTER** ~5 clean as optional filler.
