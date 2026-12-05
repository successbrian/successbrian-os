# Cycle #563 — Pharmacist + Social Worker continuation + CA DRE track continued

**Date:** 2026-08-24, Heartbeat #563 (deployed #5457-#5466: 6 pharmacists + 3 social workers + 1 CA DRE). 207 straight cycles, 3,882 total.

## Deployment

- **fresno_search pharmacists (6, Grade A full-name):** Bryan Carlson (bryan.carlson@bellsouth.net, Fresno), Cong Han (conghan@hotmail.com, Fresno), Patrick Hackett (patrickhackett64@comcast.net, Fresno), Jennifer Hudspeth (jenniferhudspeth@yahoo.com, Fresno), Andrew Liddle (andrewliddle@aol.com, Visalia), Tina Tran (tinatran811@gmail.com, Fresno).
- **fresno_search social workers (3, Grade A full-name):** Destiny Vargas (destinyvargas96@yahoo.com, Clinical, Fresno), Lia Pendergrass (liapendergrass@gmail.com, Clinical, Fresno), Amanda Frantz (amandafrantz@att.net, Clinical, Fresno).
- **CA DRE realtor (1, Grade B):** Maria Hernandez (mariah3784@hotmail.com, first+last-initial, Oxnard) — CA DRE track continued from Anther Guilas (#562).

## Routine-cycle notes

- Reused `/tmp/gb_discover_557.py` (dual-format dedup `^\|+\s*\d+\s*\|`, EQUALITY gate). All 10 emails + bold-names grep-verified 0 before deploy, 1 after.
- Transient psql `terminating connection due to administrator command` hit the social-worker query on first discover run — re-ran the social-worker query directly with a 3-attempt retry loop and recovered cleanly (56 fresh). Same transient as #559.
- co_dora_roster now truly EXHAUSTED: only 2 wrong-state gate-passing rows remain (Robert Hart=Argyle TX, Ryan Hazelwood=Saint Louis MO) — both excluded.

## Fresh pool after #563

- fresno_search pharmacists: ~50 -> ~44 remain (deploy 6).
- fresno_search social workers: ~56 -> ~53 remain (deploy 3).
- ca_dre_roster: 8 clean -> 7 clean remain (Scott White, Atulya Yogeshwar, Eugen Haulica, Gonzalo Ramos, Joseph King, Tong Wang, Karen Schmidt). Wrong-state rows excluded (Terrance Dickens=Saint George UT, Curtis Young=Las Vegas NV, Jena Bebleh=Buckeye AZ, Marcia Dapena=Wayzata MN, Laura Lussier=West Vancouver BC).
- AZ ADRE: 7 clean (unchanged). Wrong-state Baggio Saldivar=Newark CA excluded.
- nv_red_roster: 0 (EXHAUSTED). co_dora_roster: 0 clean (EXHAUSTED).

## Next (#564)

Same strategy: 6 pharmacists + 3 social workers + 1 roster realtor. Roster slot continues CA DRE (~7) then AZ ADRE (~7).
