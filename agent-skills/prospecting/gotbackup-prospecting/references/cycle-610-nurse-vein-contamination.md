# Cycle #610 — Nurse Vein Contamination + NPI Location + Intra-Dump Dedup

**Date:** 2026-08-26, Heartbeat #610 (deployed #5927-#5936: 5 counselor/SW + 2 chiropractor + 2 dietitian + 1 OT). 254 straight cycles, 4,352 total.

## Nurse vein returned 0 fresh under the strict EQUALITY gate

The #609 cycle reported "6 fresh nurses," but the strict reduced-local-part EQUALITY gate
(`norm(local) in {first, first+last, last+first, fi+last, first+li}`) yields **0 deployable nurses**
from `fresno_search`. The nurse-practitioner `primary_email` field is heavily contaminated with
spouse/other-person local-parts that FAIL name-match:

- Monica Daniels (NP) -> `aggiedentist@hotmail.com` (dentist joke, different person)
- Helen Price (NP) -> `beth@blackwelder.com` (business catch-all)
- Sue Thomas (NP) -> `am@choice.net`
- Jennifer Santos (RN) -> `2candy@bellsouth.net`
- Amy Muro (NP) -> `abedoian13@yahoo.com` (different last name)
- Ramanjot Singh (NP) -> `aalmaguer@bellsouth.net` (different person)

**Lesson:** nurse/NP fresno_search emails are ~90% dirty — do NOT trust a prior cycle's "N fresh
nurses" estimate; always re-run the strict gate. The two nurses deployed in #609 (Tyler Bandy
`mtbandy@gmail.com`, Monica Davis `mmmdavis@hotmail.com`) passed because their local-parts genuinely
matched (middle-initial/initials + last).

**Recommended cleaner nurse source:** state Board of Nursing roster scrape or NPI practice directory.
The fresno_search nurse pool is 479 rows but nearly all fail name-match.

## NPI number lives in `extra_data` JSON, not a dedicated column

`people.people` has NO `npi` column. The NPI is in the `extra_data` JSONB column as `extra_data->>'npi'`.
The `tags` column is a Postgres array (e.g. `{geo:fresno_75mi,source:npi,pipeline:oliabo_nashville,...}`).

```sql
SELECT id, first_name, last_name, primary_email, occupation, COALESCE(extra_data->>'npi','') AS npi
FROM people.people WHERE source='fresno_search' AND id IN (...);
```

`extra_data` also carries `msv_phones`, `msv_addresses`, `msv_relatives`, and `primary_phone` — use
`extra_data->>'primary_phone'` for a phone when present. Some rows carry MSV data but NO `npi` (e.g.
Maryssa Flores, Bahareh Ordoubadi in #610) — mark those "NPI: pending" in the entry.

## Intra-dump name dedup (one row per person-status-email)

A single `WHERE primary_email LIKE '%@%'` dump returns ONE ROW PER (person, status, email). The same
person can appear MULTIPLE times in the fresh pool with DIFFERENT emails. Dedup by normalized full name
WITHIN the fresh pool too, not just against deployed. Cycle #610 collapses caught:

- Christopher Long (chiro): `clong64@aol.com` AND `clong64@sbcglobal.net`
- Andrew Schroeder (chiro): `andrew.schroeder@msn.com` AND `andrew_schroeder@live.com`
- Amanda Maestas (RD): `amandamaestas83@gmail.com` AND `amaestas@mindspring.com`
- Melinda Armendariz (massage): `melindaarmendariz@yahoo.com` AND `melinda.armendariz@hotmail.com`

Use a `seen_name` set on `norm(first + ' ' + last)` while iterating candidates; keep only the first
(highest-score) row per person.

## Whitelist additions

- `fuse.net` = Cincinnati Bell legacy ISP — legit personal email (deployed `vcarrasco@fuse.net` was
  eligible but not deployed). Added to the personal-domain whitelist.
- `mac.com` = legacy Apple personal email (now icloud). Accept alongside icloud/me.

## fresno_search occupation distribution (full, cycle #610)

`source='fresno_search'` rows with email, grouped by occupation (counts are RAW, pre-gate):

| occupation group | ~rows w/ email |
|---|---|
| pharmacist | 628 |
| social worker | 511 |
| dentist | 390 |
| nurse practitioner | 367 |
| psychologist | 312 |
| physical therapist | 222 |
| physician | 215 |
| optometrist | 135 |
| chiropractor | 106 |
| dietitian | 98 |
| occupational therapist | 66 |
| massage therapist | 42 |
| counselor (mental health) | 29 |
| registered nurse | 23 |

Only counselor/SW, chiropractor, dietitian, OT, and massage groups currently yield name-matched
personal emails under the EQUALITY gate. Pharmacist/dentist/physician/psychologist pools are large but
their email quality has not been re-probed with the EQUALITY gate since #552 — worth a probe when
current veins thin. See also `references/cycle-552-gate-correction-pharmacist-vein.md` for the original
multi-profession vein discovery.
