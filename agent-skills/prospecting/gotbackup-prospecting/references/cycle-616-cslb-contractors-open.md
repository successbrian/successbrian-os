# Cycle #616 — cslb_contractors SMALL-BIZ VEIN OPENED + npi_visalia drawdown continued

10 deployed (#5987-#5996): Psychologist(2) + Optometrist(2) + Acupuncturist(1) + Chiro(1) + PT(1) + SW(1) + Licensed Contractor(2).
4,412 total leads. 260 straight cycles (#357-#616).

## What changed

1. **cslb_contractors VEIN OPENED (small-biz-owner).** First 2 contractors deployed:
   - Diana Smith (diana.smith11@att.net) — CEO/President, Longhorn Electric Inc, CSLB License #1007071, Barstow CA.
   - Douglas Parker (dparker290@aol.com) — RMO/CEO, Alpha Environmental Engineering Construction, CSLB License #1007226, Corona CA.
   - Both are contractor PRINCIPALS with company name + license number + role embedded in `extra_data->notes` (not a top-level `license_type`/`classification`/`license_number` key).
   - `extra_data` shape: `{"notes": "CSLB contractor principal | Business: <NAME> | License: <NUM> | Role: <ROLE> | ...", "metadata": {...}, "mirror_from": "scraper_direct", "quality_score": 50}`.
   - Query for the next drawdown: `SELECT id, first_name, last_name, city, state, primary_email, extra_data->>'notes' FROM people.people WHERE source='cslb_contractors' AND primary_email ~ '@'`.
   - ~2,900 fresh name-matched personal-email contractors remain. Prioritize principals with a company name in `extra_data->notes`.

2. **npi_visalia drawdown continued** — 8 more deployed from the named reserve pool (psychologist + optometrist veins opened; acupuncturist re-opened).

## Name-match gate notes

- Contractor local-parts pass the same reduced-local-part EQUALITY gate (e.g. `diana.smith11` -> `dianasmith` = first+last; `dparker290` -> `dparker` = first-initial+last).
- cslb_contractors `status` is often empty or `dead_domain` (false flag per #541) — deploy anyway.

## Next (#617)

1. npi_visalia ~44 fresh (remaining psychologist, optometrist, NP, SW, massage, dietitian, physician).
2. cslb_contractors ~2,900 — draw 2-5 per cycle alongside npi_visalia to balance healthcare + small-biz.
3. AVOID: pharmacist (closed), dentist (mined), ny_socrata_roster (bust).
