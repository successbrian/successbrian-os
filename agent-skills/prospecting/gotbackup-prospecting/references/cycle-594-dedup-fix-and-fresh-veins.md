# Cycle #594 — Dedup Bug Fix + 203 Fresh Un-Mined Sub-Verticals

## 1. The dedup bug (near-duplicate deployment)

The first-pass dedup regex was `re.match(r'^\|\s*\d+\s*\|', line)` — single pipe. This
matches the headerless `| NNNN |` format but **silently misses the ~1,022 legacy
`|||||| NNNN |` 6-pipe rows** still in the leads file (cycles #118-#582 era).

Consequence: Rahul Golani (rgolani@gmail.com) and Miroslav Stanic (mstanic@gmail.com)
surfaced as "fresh" — but both were already deployed in Cycle #583 as #5662 and #5664
(legacy format). They were written as #5771/#5772 before email-grep verification caught it.

**CORRECT regex (mandatory):**
```python
pat = re.compile(r'^\|+\s*\d+\s*\|')   # \|+ matches BOTH | NNNN | and |||||| NNNN |
```
Always build `deployed_emails` + `deployed_names` (norm'd) with this pattern. Then
belt-and-suspenders: `grep -cF "<email>" leads-found.md` on every candidate — count must
be 0 before deploy, and exactly 1 after.

## 2. The "EXHAUSTED" assumption is FALSE

The pipeline had labeled fresno_search dentists/psychologists/NPs/RNs/pharmacists/social
workers as EXHAUSTED and was scouting new sources (ny_socrata_roster). The corrected dedup
reveals fresno_search actually holds **~203 fresh candidates across 8 sub-verticals the
pipeline NEVER mined** — the prior "exhausted" labels came from a narrow profession filter
(dentist/psychologist/NP/RN/pharmacist/social-worker only), not actual depletion:

| Sub-vertical | Fresh | Notes |
|--------------|-------|-------|
| Physician / PA (PA-C, MD, DO) | ~55 | HIPAA patient records, many 1099/locum = no employer IT |
| Physical Therapist | ~41 | hands-on, one injury stops the income |
| Registered Dietitian | ~29 | self-employed private practice |
| Optometrist (OD) | ~24 | HIPAA patient records, never mined |
| Chiropractor / Acupuncturist | ~20 | hands-on |
| Counselor / Social Worker | ~17 | mental-health HIPAA |
| Massage Therapist | ~9 | hands-on |
| Occupational Therapist | ~8 | hands-on |

Total ~203 fresh = ~20 more cycles. **No new source scouting needed** — the ny_socrata_roster
probe is dead (36 email rows, ZERO occupation; raw roster 343,693 rows with 12 emails), so
pivoting back to un-mined fresno_search sub-verticals is the correct move.

## 3. Classification keywords (fresno_search occupation strings)

- Physician/PA: `physical therap` NOT matched; use `physician`, `pa-c`, `p.a.`, `md`, `d.o.`
- PT: `physical therap`
- OT: `occupational therap`
- Dietitian: `dietitian`, `dietician`, `nutrition`
- Optometrist: `optometrist`, `o.d.`
- Chiro/acu: `chiropract`, `acupunctur`
- Counselor/social: `counselor`, `social work`, `mft`, `lcsw`, `lpc`, `psycholog`, `addiction`

## 4. Next cycle (#595) strategy

1. OPEN PHYSICIAN/PA VEIN — deploy 5-6 PA-C/physicians as primary.
2. OPEN PHYSICAL THERAPIST VEIN — deploy 4-5 PTs as filler.
3. Follow-on: dietitians, optometrists, chiropractors.
