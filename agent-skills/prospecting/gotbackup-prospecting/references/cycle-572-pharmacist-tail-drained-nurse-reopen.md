# Cycle #572 — Pharmacist first-only tail drained + social worker + AZ ADRE (Tucson)

**Date:** 2026-08-24, Heartbeat #572 (deployed #5547-#5556: 6 pharmacists + 3 social workers + 1 AZ ADRE). 216 straight cycles, 3,972 total.

## Deployment

- **fresno_search pharmacists (6, Grade B first-only tail):** Xin Cheng (xin0558@gmail.com, Fresno), Adrianne Cruz (adrianne0228@gmail.com, Fresno), Khanh Do (khanh0214@hotmail.com, Clovis), Phuong Lam (phuong562@yahoo.com, Hanford), Diana Laurent (diana102579@yahoo.com, Fresno), Carrie Vue (carrie.369@gmail.com, Fresno). All first-name+digits single-token local-parts.
- **fresno_search social workers (3, Grade A full-name):** Hector Cerda (hectorcerda@angelfire.com, first+last, Fresno), Blanca Godinez (godinezblanca70@hotmail.com, last+first, Clinical, Fresno), Theresa Carter (cartertheresa944@gmail.com, last+first, Fresno).
- **AZ ADRE realtor (1, Grade B fi+last):** Graciela Valenzuela (gvalenzuela@yahoo.com, Tucson).

## Key milestone: pharmacist vein FULLY DRAINED

The fresno_search pharmacist vein is now EXHAUSTED. #572 deployed the final 6 first-only tail
candidates (all first-name+digits Grade B). No pharmacists remain gate-passing.

## Fresh pool after #572 (from /tmp/gb_discover via 7 TSV extracts + /tmp/gb_filter_572.py)

- fresno_search pharmacists: EXHAUSTED (0 remain).
- fresno_search social workers: 38 fresh -> ~35 remain (3 deployed). Full-name Grade A still abundant.
- fresno_search nurses: 15 fresh (unchanged) — REOPEN next cycle. Stronger fi+last/first+last patterns.
- fresno_search psychologists: 69 fresh — LARGE NEW VEIN (probe was run, ready to open).
- fresno_search dentists: 66 fresh — LARGE NEW VEIN (probe was run, ready to open).
- AZ ADRE: 9 gate-passing -> 6 clean remain (Amanda Brown, Andrew Brown, Danielle Leavitt, Alexandra Smith, Curtis Hill + Graciela Valenzuela deployed). Wrong-state Newark CA: Paul Anderson, Michelle Fenstermaker, Baggio Saldivar.
- ca_dre_roster: 7 fresh but ALL wrong-state (Buckeye CA, Wayzata CA, Saint George CA, West Vancouver BC, Mooresville CA, Irvine CA=Hong Xu backup, Las Vegas NV). EXHAUSTED.
- nv_red_roster / co_dora_roster: EXHAUSTED.

## Next (#573)

1. **NURSE VEIN REOPEN** — fresno_search nurses (~15 fresh, stronger fi+last/first+last patterns) as co-primary.
2. **CONTINUE SOCIAL WORKER VEIN** — fresno_search social workers (~35 gate-passing full-name).
3. **CONTINUE AZ/ADRE ROSTER** — ~5 clean remain.
4. **CONSIDER PSYCHOLOGIST/DENTIST VEIN** — fresno_search psychologist (~69) / dentist (~66) are large fresh pools, ready when nurse + social worker slow.

## Execution note

- Reused the two-stage discover/filter approach: 7 separate `psql COPY ... TO STDOUT WITH CSV HEADER`
  commands (one per terminal call) writing TSV extracts to /tmp, then `/tmp/gb_filter_572.py`
  applies whitelist + reduced-local-part EQUALITY gate + dual-format dedup. Output `/tmp/gb_fresh_572.json`.
- Deployed via SAFE-APPEND: `cp leads-found.md.bak.cycle572` + `patch` 2 header lines + `cat >>` the
  `/tmp/gb_cycle572.md` block. Verified 10 emails + 10 bold-names = exactly 1 each, 7-pipe hygiene = 0.
- Total single-pipe lead rows went 2944 -> 2954 (+10).
