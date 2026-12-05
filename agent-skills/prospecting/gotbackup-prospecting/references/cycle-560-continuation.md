# Cycle #560 — Pharmacist + Social Worker continuation + CO DORA track OPENED

**Date:** 2026-08-24, Heartbeat #560 (deployed #5427-#5436: 6 pharmacists + 3 social workers + 1 CO DORA). 204 straight cycles, 3,852 total.

## Deployment

- **fresno_search pharmacists (6, Grade A full-name):** Robin Conyers (robin8029@yahoo.com, Fresno), Xueyun Wang (wang.xueyun@yahoo.com, Tulare), Hung Tran (hung_19082@yahoo.com, Fresno), Thomas Vu (thomasvu99@hotmail.com, Fresno), Ana Ly (analy@msn.com, Fresno), Jasmin Patel (jasmin.patel2@verizon.net, Madera).
- **fresno_search social workers (3, Grade A full-name):** Elvia Gutierrez (gutierrezelvia16@yahoo.com, Social Worker, Fresno), Simon Puente (simonpuente@hotmail.com, Clinical, Fresno), Fernando Santoyo (fernandosantoyo2012@yahoo.com, Social Worker, Madera).
- **CO DORA realtor (1, Grade B):** Gloria Jackson (gjac52kson@gmail.com, first-initial+last, Erie) — roster slot rotated from exhausted NV/RED to CO DORA.

## Routine-cycle notes

- Reused `/tmp/gb_discover_557.py` unchanged (dual-format dedup `^\|+\s*\d+\s*\|`, EQUALITY gate).
- No gate/dedup fixes needed — clean continuation. All 10 emails grep-verified 0 before deploy.
- Roster wrong-state filters applied manually: co_dora_roster had 4 gate-passing (Gloria Jackson Erie CO, Jeffrey Post Salida CO clean; Robert Hart Argyle TX + Ryan Hazelwood Saint Louis MO rejected). ca_dre_roster 14 → 9 clean (Saint George UT, Las Vegas NV, Buckeye AZ, Wayzata MN, West Vancouver BC rejected). AZ ADRE 8 → 7 clean (Newark CA rejected).

## Fresh pool after #560

- fresno_search pharmacists: ~67 -> ~61 remain (deploy 6).
- fresno_search social workers: ~65 -> ~62 remain (deploy 3).
- co_dora_roster: 2 -> 1 clean (Jeffrey Post) — Gloria Jackson deployed.
- ca_dre_roster: 9 clean — unchanged.
- AZ ADRE: 7 clean — unchanged.
- nv_red_roster: 0 (EXHAUSTED).

## Next (#561)

Same strategy: 6 pharmacists + 3 social workers + 1 roster realtor. Roster slot: CO DORA (Jeffrey Post) then CA DRE then AZ ADRE.
