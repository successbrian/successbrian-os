# Cycle #615 — npi_visalia Source Opened + ny_socrata BUST + cslb_contractors Secondary

10 deployed (#5977-#5986): NP(2) + Social Worker(2) + PT(2) + Chiro(2) + OT(1) + PA-C(1).
4,402 total leads. 259 straight cycles (#357-#615).

## Source census (people_unified.people.people, `primary_email ~ '@'`)

| Source | Email-bearing rows | Verdict |
|---|---|---|
| npi_visalia | 555 | **NEW ACTIVE VEIN** — Visalia CA healthcare. ~52 fresh name-matched remain. |
| cslb_contractors | 21,994 | **SECONDARY VEIN** — CA licensed contractors (small biz owners). ~2,900+ name-matched personal-email. |
| ny_socrata_roster (unified_agents\|) | 36 | **BUST** — thatsthem mass-match contamination (matched_persons 21-26). Do NOT revisit. |
| ny_socrata_roster (migrated_clean:) | 12 | BUST — same contamination. |

## npi_visalia occupation distribution (email-bearing)

physician ~119, NP ~63, pharmacist ~89 (CLOSED), social worker ~55, psychologist ~71,
PT ~45, dentist ~36, optometrist ~36, chiro ~18, massage ~5, OT ~5, dietitian ~5,
acupuncturist ~4, RN ~3.

## Key findings

1. **ny_socrata_roster "132K untapped" is a FALSE lead.** Only 36 rows carry emails, all
   contaminated by thatsthem.com mass-match (one row has `matched_persons: 26`, phones/addresses
   from 26 different people). The description's "~132K untapped" refers to TOTAL rows (most NULL email).
2. **npi_visalia is the real vein.** NPI-derived healthcare providers in Visalia CA. Emails are
   MSV-verified personal webmail/ISP with clean name-matched local-parts. SW rows carry PERSONAL
   emails (alopez5222@aol.com, jenniep3@aol.com) — this RE-OPENS the social-worker vein that #613
   declared dead on fresno_search agency/catch-all emails.
3. **npi_visalia extra_data has NO `npi` or `license_number` field** — it's MSV-enriched
   (msv_phones, msv_addresses, msv_relatives, vera_enrichment). Mark "NPI: pending" in entries.
4. **cslb_contractors is the small-biz-owner vein.** Occupation column is empty; license_type is in
   `extra_data` (REAL ESTATE-style but contractors). Emails mostly legacy ISP (sbcglobal.net) flagged
   dead_domain — per #541, dead_domain is a FALSE flag, deploy anyway. ~2,900+ name-matched personal
   emails pass the reduced-local-part gate. Strong fit: 1099 license-holders, client contracts, no
   employer safety net.

## Proven filter script

`/tmp/gb_filter_615.py` — dumps npi_visalia + cslb_contractors, applies personal-domain whitelist +
reduced-local-part EQUALITY gate (`norm(local) in {first, first+last, last+first, fi+last, first+li}`),
dedups against 2,813 deployed emails + 4,217 deployed names. Found 3,010 fresh candidates.

## Next cycle (#616) priority

1. npi_visalia remaining ~52 (psychologist, optometrist, massage, acupuncturist, NP, SW, PT, chiro).
2. cslb_contractors small-biz-owner vein (~2,900 fresh) — first contractor deployment.
3. AVOID: pharmacist (closed), dentist (mined), ny_socrata_roster (bust).
