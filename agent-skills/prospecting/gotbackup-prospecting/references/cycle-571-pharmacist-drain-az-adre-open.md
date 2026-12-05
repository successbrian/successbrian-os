# Cycle #571 — Pharmacist strong-pool drain + first-only tail + AZ ADRE open

**Date:** 2026-08-24, Heartbeat #571 (deployed #5537-#5546: 6 pharmacists + 3 social workers + 1 AZ ADRE). 215 straight cycles, 3,962 total.

## Deployment

- **fresno_search pharmacists (6):** George Mikhail (gmikhail77@gmail.com, fi+last, Fresno), Brandon Tang (btang8888@gmail.com, fi+last, PhC, Fresno), Ger Thao (gthao.89@gmail.com, fi+last, Fresno) — Grade A; Rajeev Pandey (rajeev0347@yahoo.com, first-only), Sukhpreet Kaur (sukhpreet@verizon.net, first-only, Clovis), Yesake Abaye (yesake101@aol.com, first-only) — Grade B.
- **fresno_search social workers (3, Grade A full-name):** Alfredo Ceja (alfredoceja123@gmail.com, first+last, Tulare), Juanita Rios (juanitarios@rcn.com, first+last, Clinical, Fresno), Lucia Rodriguez (lucia.rodriguez@angelfire.com, first+last, Tulare).
- **AZ ADRE realtor (1, Grade A):** Andrea S. Nelson (andreasnelson04@yahoo.com, first+last, Scottsdale).

## Key milestone: pharmacist STRONG pool drained

The fresno_search pharmacist fi+last pool is now fully exhausted. #571 deployed the last 3 fi+last
(George Mikhail, Brandon Tang, Ger Thao) then opened the **first-only tail** (3 Grade B: Rajeev Pandey,
Sukhpreet Kaur, Yesake Abaye). The tail is single-token local-parts (first-name-only) that pass the
EQUALITY gate (`local == first` after norm strips digits). These are weaker matches — mark Grade B.

## Fresh pool after #571 (from /tmp/gb_discover_571.py + /tmp/gb_filter_571.py)

- fresno_search pharmacists: 12 fresh -> ~6 remain (all first-only tail: Xin Cheng, Adrianne Cruz, Khanh Do, Phuong Lam, Diana Laurent, Carrie Vue).
- fresno_search social workers: 41 fresh -> ~38 remain (deploy 3). Still many full-name Grade A.
- fresno_search nurses: 15 fresh (unchanged) — stronger fi+last/first+last/last+first patterns. REOPEN next.
- AZ ADRE: 7 clean -> ~6 remain (Alexandra Smith, Amanda Brown, Andrew Brown, Danielle Leavitt, Graciela Valenzuela, Curtis Hill). Wrong-state Newark CA: Paul Anderson, Michelle Fenstermaker, Baggio Saldivar.
- ca_dre_roster: 7 fresh but ALL wrong-state (Buckeye CA, Wayzata CA, Saint George CA, West Vancouver BC, Mooresville CA, Irvine CA=Hong Xu backup, Las Vegas NV). EXHAUSTED.
- nv_red_roster / co_dora_roster: EXHAUSTED.

## Next (#572)

Pharmacist tail (~6 first-only) + reopen nurse vein (~15, stronger patterns) as co-primary. Continue social worker (~38). Continue AZ ADRE roster (~6 clean). Consider fresno_search psychologist (~22) / dentist (~18) probe once pharmacist + nurse drain.

## Execution note

- Discover used a two-stage approach this cycle: `psql COPY ... TO STDOUT WITH CSV` written to TSV files
  (run one query per terminal call to avoid "terminating connection due to administrator command" when
  running 5+ COPY queries in a single subprocess loop), then a separate filter script
  (`/tmp/gb_filter_571.py`) applies whitelist + EQUALITY gate + dual-format dedup. Reusable.
- Entries inserted via `patch` (match unique `### Category Breakdown (Cycle #570)` heading, prepend entries),
  summary appended via `cat >>`. Backup: `leads-found.md.bak.cycle571`.
