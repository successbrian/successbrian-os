# Cycle #1020 Format Drift + Source Probe Learnings

## Format Drift Fix
`leads-found.md` contains legacy rows with **0 leading pipes** (e.g. `101| 274435635 | **Byron Jacobson** | ...`). These were inserted by an older process and cause the cycle script to abort with "ABORT: N non-lead lines remain" because the row-matching regex expected leading pipes.

**Fix applied:**
- Changed `ROW_RE` from `r'^\|+\s*(\d+)\s*\|'` to `r'^\|*\s*(\d+)\s*\|'` in all 4 locations (known extraction, non-lead filter, rebuild dedup, final ID count).
- Added a one-time cleanup step that strips malformed legacy rows matching `^\d{1,3}\| [\*\d]` before the next cycle run.

## Source Rotation Changes
**Retired (dead, 0 fresh leads):**
- `fastexpert_realtor`
- `church_staff_atlanta`
- `npi_nashville_Nurse_Practitioner`

**New probes (productive):**
- `unified_agents|ca_dre_roster` — CA real estate agents, 498 deployable in DB, 2 added this cycle
- `npi_madera` — healthcare professionals (social workers, pharmacists, PTs, physicians, dentists, psychologists, chiropractors, dietitians), 279 deployable in DB, 2 added this cycle

**Nurse source off-cycles:** `npi_visalia` and `npi_clovis` can return 0 fresh candidates in a cycle. This is normal exhaustion, not a bug. Caps remain at 3 each; rely on other source families when nurses are dry.

## Classification Addition
Added `kind='health'` path for NPI medical sources (`npi_madera`, `npi_hanford`). Maps occupations to profession labels:
- nurse/practitioner → Nurse Practitioner / Registered Nurse + NURSE_FIT
- pharmacist → Pharmacist + HEALTHCARE_FIT
- physical therapist → Physical Therapist + HEALTHCARE_FIT
- physician → Physician + HEALTHCARE_FIT
- dentist → Dentist + HEALTHCARE_FIT
- psychologist → Psychologist + HEALTHCARE_FIT
- chiropractor → Chiropractor + HEALTHCARE_FIT
- dietitian/nutritionist → Dietitian / Nutritionist + HEALTHCARE_FIT
- social worker → Social Worker + HEALTHCARE_FIT
- optometrist → Optometrist + HEALTHCARE_FIT
- massage therapist → Massage Therapist + HEALTHCARE_FIT
- fallback → Healthcare Professional + HEALTHCARE_FIT

## Junk Domain / Blocklist Additions
- `trb.bank` added to `JUNK_DOMAINS` (bank corporate domain join error in cslb_contractors).
- Blocklisted IDs: 240494382 (Pablo Rosas / prosas@trb.bank), 240494383 (Julissa Gomez / JULISSA_SBONE@YAHOO.COM — first-name match only, surname absent), 1107093 (Monica Cortez / monicamares@msn.com — partial name mismatch).

## Verification
Ad-hoc verifier confirmed: script runs cleanly, no malformed rows remain, all 10 new leads present, new source probes have 777 deployable leads in DB.
