# Cycle #576 -- Psychologist vein continues + DENTIST vein OPENED + nurse tail drained

**Date:** 2026-08-25, Heartbeat #576 (deployed #5587-#5596: 4 psychologists + 2 nurses + 2 social workers + 2 dentists). 220 straight cycles, 4,012 total.

## Deployment

- **fresno_search psychologists (4, Grade A full-name):** Michelle Delatorre (michelle.delatorre@sbcglobal.net, School, first+last), Kristin Hibbard (kristinhibbard@hotmail.com, Clinical, first+last), Sharon Johnson (johnsonsharon925@gmail.com, last+first), Maribel Galaviz (maribelgalaviz@yahoo.com, School, first+last).
- **fresno_search nurses (2, Grade B):** Jaswinder Sidhu (jsidhu@onebox.com, NP Family, fi+last), Jasdeep Dhillon (jasdeepd@go.com, NP Family, first+li).
- **fresno_search social workers (2, Grade B fi+last):** David Moton (dmoton@hotmail.com, Clinical), Mui Gip (mgip@aol.com, Clinical).
- **fresno_search dentists (2, Grade A full-name) -- DENTIST VEIN OPENED:** Keith Berryhill (keithberryhill@gmail.com, DDS, first+last), Ryan Dunlop (ryan.dunlop@earthlink.net, DMD, first+last).

## Fresh pool after #576 (from /tmp/gb_prospect_575.py, re-run as discover)

- fresno_search psychologists: 75 fresh -> ~71 remain (deploy 4). PRIMARY VEIN.
- fresno_search dentists: 78 fresh -> ~76 remain (deploy 2). VEIN OPENED.
- fresno_search social workers: 28 fresh -> ~26 remain (deploy 2).
- fresno_search nurses: 7 fresh -> ~5 remain (deploy 2). All Grade B fi+last/first+li tail.
- fresno_search pharmacists: EXHAUSTED.
- nv_red_roster / co_dora_roster / ca_dre_roster: EXHAUSTED.
- AZ ADRE: ~5 clean remain (Amanda Brown, Andrew Brown, Danielle Leavitt, Alexandra Smith, Curtis Hill).

## Same-person multi-email duplicates to watch (deploy once)

The fresno_search discover dedups by email but NOT by person-id. Manual pass needed for future cycles (deploy each name ONCE):

- Psychologist: Brad Lyons (blyons@mailcity.com AND bradlyons946@outlook.com), Alexia Morgan (alexia.morgan@gmail.com AND alexia.morgan12705@yahoo.com), Brandon Foster (brandon.foster@aol.com AND bfoster2004@ptd.net).
- Social worker: Scott Hollander (shollander@netzero.net AND shollander@charter.net).
- Dentist (many): Mark Cave (markcave@aol.com AND mcave@tampabay.rr.com), Ayman Ismail (aismail@comcast.net AND aismail@att.net), Roger Webster (rwebster@yahoo.com AND roger.webster@att.net), Mariya Grigoryan (mariya.grigoryan@aol.com AND mariya2005@yahoo.com), Mike Hsu (mike.hsu@hotmail.com AND mhsu1974@gmail.com), Jim Martinez (jimmartinez@ix.netcom.com AND jim.martinez@earthlink.net), Kenneth Pierson (kenneth.pierson@tivejo.com AND kennethp4035@aol.com), Jaime Tobon (jtobon@iwon.com AND jtobon@yahoo.com).

## Execution note

- Reused `/tmp/gb_prospect_575.py` verbatim as the discover script (dumps fresno_search for nurse/social-worker/psycholog/dentist, applies whitelist + EQUALITY gate + dual-format dedup). The four professions are all in one query; output groups fresh candidates by profession.
- Deployed via SAFE-APPEND: `cp leads-found.md leads-found.md.bak.cycle576` + `patch` 2 header lines + `cat /tmp/gb_cycle576.md >>`. Verified 10 IDs #5587-#5596 each = 1 entry line with email+bold name, 10 emails = 1 occurrence each, 7-pipe hygiene = 0, tail = new #576 generator line.
- Entry count note: grep-based count (6-pipe + headerless) runs ~6 below the official header count (pre-existing multi-format drift, not introduced this cycle). Official count 4,002 -> 4,012.

## Next (#577)

1. **CONTINUE PSYCHOLOGIST VEIN** (~71) primary, deploy 4-5.
2. **CONTINUE DENTIST VEIN** (~76, opened) co-primary, deploy 3-4.
3. **CONTINUE SOCIAL WORKER VEIN** (~26) co-primary.
4. **DRAIN NURSE TAIL** (~5, all Grade B) as filler.
5. **AZ/ADRE ROSTER** ~5 clean as optional filler.
