# Cycle #558 — Pharmacist + Social Worker continuation (routine)

**Date:** 2026-08-24, Heartbeat #558 (deployed #5407-#5416: 6 pharmacists + 3 social workers + 1 NV/RED). 202 straight cycles, 3,832 total.

## Deployment

- **fresno_search pharmacists (6, Grade A full-name):** Anthony Drew (adrew32@gmail.com, Fresno), Nicholas Stearns (nstearns@yahoo.com, Fresno), Lina Vang (lina.vang41@yahoo.com, Fresno), Deepa Ramaswamy (deepa66@hotmail.com, Fresno), Kraig Sells (ksells0427@gmail.com, Visalia), Thoai Vu (thoai.vu@yahoo.com, Hanford).
- **fresno_search social workers (3, Grade A full-name):** Delia Gonzalez (deliag_79@hotmail.com, Clinical, Fresno), Donna Devlin (donnad4154@gmail.com, Clinical, Madera), Alejandra Castellon (alejandra.castellon12@gmail.com, Visalia).
- **NV/RED realtor (1, Grade B):** Claudia Molinet (molinetclaudia@aol.com, Pahrump, last-first).

## Routine-cycle notes

- Reused `/tmp/gb_discover_557.py` unchanged for #558 (reads the live leads file, dual-format dedup `^\|+\s*\d+\s*\|`, EQUALITY gate). No code changes needed.
- This cycle needed NO gate/dedup fixes — it was a clean continuation of the #552-#557 pharmacist + social worker + roster strategy.
- Same-person multi-email duplicates (from #555 watch list) were NOT selected; the discover script's `seen_name` check also skips second-email rows automatically.

## Fresh pool after #558

- fresno_search pharmacists: 79 -> ~73 remain (deploy 6).
- fresno_search social workers: 71 -> ~68 remain (deploy 3).
- nv_red_roster: 2 -> ~1 remain (Crystal Jackson) (deploy 1).
- co_dora_roster: 2 clean (Gloria Jackson, Jeffrey Post) — unchanged.
- ca_dre_roster: 9 clean — unchanged (wrong-state rows excluded).
- AZ ADRE: 7 clean — unchanged (wrong-state Newark-CA row excluded).

## Next (#559)

Same strategy: 6 pharmacists + 3 social workers + 1 roster realtor (finish NV/RED with Crystal Jackson, then rotate to CO DORA / CA DRE / AZ ADRE).
