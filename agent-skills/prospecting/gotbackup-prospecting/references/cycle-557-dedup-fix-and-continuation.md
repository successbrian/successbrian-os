# Cycle #557 — Dedup regex fix + Pharmacist/Social Worker continuation

**Date:** 2026-08-24, Heartbeat #557 (deployed #5397-#5406: 6 pharmacists + 3 social workers + 1 NV/RED). 201 straight cycles, 3,822 total.

## Deployment

- **fresno_search pharmacists (6, Grade A full-name):** Xiaoxi Wang (xiaoxi.wang@gmail.com, Visalia), James Usher (james.usher@cox.net), Charles Alexander (charles.alexander@earthlink.net), Vy Tran (vy.tran@yahoo.com), An Pham (anpham@peoplepc.com), Won Moon (wonmoon@yahoo.com).
- **fresno_search social workers (3, Grade A full-name, all Clinical):** James Pryce (prycejames777@gmail.com, last-first), Heather Rangel (heather.rangel@hotmail.com), Natalie Moua (nataliemoua48@gmail.com).
- **NV/RED realtor (1, Grade B):** Dawn Matthews (matthewsdawn@q.com, Las Vegas, last-first).

## CRITICAL BUG FIX — dedup must parse BOTH headerless AND 6-pipe formats

The #554 cycle regressed to 6-pipe format (`|||||| NNNN |`) for its 10 entries. A discover script
using only the headerless dedup regex `^\|\s*\d+\s*\|` will treat those 6-pipe entries as NOT-deployed,
producing FALSE-FRESH candidates. In #557 the initial run surfaced 3 already-deployed names as "fresh":
Alden Klemm (#5367), Porfirio Ramos (#5371), Frank Quatraro (#5369). The full #554 6-pipe set is:
Alden Klemm, Ashley Ewen, Frank Quatraro, Melissa Sakowski, Porfirio Ramos, Saumya Papneja,
Apneet Mann, Ashley Champlin, Cody Harrell, Nicholas DiPuccio (#5367-#5376).

**FIX:** use `re.match(r"^\|+\s*\d+\s*\|", line)` (one-or-more leading pipes) for the dedup
deployed-row detection. This matches headerless (`| 5390 |`), 6-pipe (`|||||| 5367 |`), and any
7-pipe lines. The stale `cycle-541-roster-drawdown.md` reference uses the headerless-only regex —
do NOT copy it verbatim.

After the fix, the fresh gate-passing counts corrected from 91→85 pharmacists (6 #554 names removed)
and nv_red 4→3 (Nicholas DiPuccio removed).

## Ground-truth fresh pool after #557 (from /tmp/gb_discover_557.py, EQUALITY gate + dual-format dedup)

- fresno_search pharmacists: 85 fresh -> ~79 remain (deploy 6).
- fresno_search social workers: 74 fresh -> ~71 remain (deploy 3).
- nv_red_roster: 3 fresh -> ~2 remain (Claudia Molinet, Crystal Jackson).
- co_dora_roster: 4 fresh, 2 wrong-state (Robert Hart=Argyle TX, Ryan Hazelwood=Saint Louis MO) -> 2 clean (Gloria Jackson, Jeffrey Post).
- ca_dre_roster: 14 fresh, 5 wrong-state (Saint George UT, Las Vegas NV, Buckeye AZ, Wayzata MN, West Vancouver BC) -> 9 clean.
- AZ ADRE: 8 fresh, 1 wrong-state (Baggio Saldivar=Newark CA) -> 7 clean.

## Reusable discover script

`/tmp/gb_discover_557.py` — dumps fresno_search (pharmacist + social worker, state='CA') plus the
four roster tracks, applies the expanded domain whitelist + reduced-local-part EQUALITY gate +
dual-format (headerless + 6-pipe) email/name dedup. Reuse for #558 by editing the deployed_emails set.
