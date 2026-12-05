# Cycle #569 — Pharmacist + Social Worker continuation + CA DRE track (Tong Wang)

**Date:** 2026-08-24, Heartbeat #569 (deployed #5517-#5526: 6 pharmacists + 3 social workers + 1 CA DRE). 213 straight cycles, 3,942 total.

## Deployment

- **fresno_search pharmacists (6, Grade A):** Wenbo Liu (wenbol@yahoo.com, first+last-initial, Fresno), Amanda Olvera (a82olvera@aol.com, first-initial+last, Fresno), Chinyere Opara (copara@peoplepc.com, first-initial+last, Fresno), Sunil Sonawane (ssonawane@aol.com, first-initial+last, Fresno), Irwin Chow (ichow1@gmail.com, first-initial+last, Fresno), Nicole Rubio (nrubio@flash.net, first-initial+last, Madera).
- **fresno_search social workers (3, Grade A full-name):** Mayra Delgado (mayra.delgado@excite.com, Fresno), Lily Mendoza (lily.mendoza@yahoo.com, Fresno), Vanessa Castillo (vanessa.castillo@att.net, Fresno).
- **CA DRE realtor (1, Grade B):** Tong Wang (tongw@altavista.com, first+last-initial, Yorba Linda).

## Routine-cycle notes

- Reused `/tmp/gb_discover_557.py` (dual-format dedup `^\|+\s*\d+\s*\|`, EQUALITY gate). All 10 emails + names grep-verified 0 before deploy, 1 after.
- Pharmacist pool now FULLY degraded to fi+last/first+li/first-name-only local-parts — no full-name (first.last) Grade A remains. The 6 picked here are all fi+last/first+last-initial (strongest remaining pattern). Grade A retained at vertical level per #567/#568 convention.
- The first-name-only pharmacists (yesake101, rajeev0347, carrie.369, phuong562, khanh0214, adrianne0228, sukhpreet, diana102579, xin0558) remain in reserve — weaker single-token local-parts, deploy only after fi+last pool drains.
- Social workers still have full-name Grade A (mayra.delgado, lily.mendoza, vanessa.castillo) — deployed 3 here. Many more full-name remain (Alfredo Ceja, Theresa Carter, Ashlee Sanchez, Blanca Godinez godinezblanca70, Eugenie Baranoff, etc.).

## Fresh pool after #569

- fresno_search pharmacists: 20 fresh -> ~14 remain (deploy 6). Mostly fi+last/first+li + first-name-only tail.
- fresno_search social workers: 38 fresh -> ~35 remain (deploy 3). Still many full-name Grade A.
- ca_dre_roster: 2 clean -> 1 clean remain (Karen Schmidt, Chino Hills). Tong Wang deployed. Wrong-state excluded: Saint George (Terrance Dickens), Las Vegas NV (Curtis Young), Buckeye AZ (Jena Bebleh), Wayzata MN (Marcia Dapena), West Vancouver BC (Laura Lussier).
- AZ ADRE: 7 clean (unchanged) — Andrea S Nelson, Alexandra Smith, Amanda Brown, Andrew Brown, Danielle Leavitt, Graciela Valenzuela, Curtis Hill. Wrong-state: Baggio Saldivar=Newark CA.
- nv_red_roster: 0 (EXHAUSTED). co_dora_roster: 0 clean (EXHAUSTED — Robert Hart Argyle TX + Ryan Hazelwood Saint Louis MO both wrong-state).

## Next (#570)

Same strategy: 6 pharmacists + 3 social workers + 1 roster realtor. Roster slot finishes CA DRE (Karen Schmidt, ~1) then rotates to AZ ADRE (~7). Pharmacist pool drains toward first-name-only tail; consider reopening nurse vein or probing fresno_search psychologist/dentist (per #552 probe: psychologist 22, dentist 18 fresh) once pharmacist pool drops below ~10.
