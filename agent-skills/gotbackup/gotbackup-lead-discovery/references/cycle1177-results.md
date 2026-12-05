# Cycle #1177 Results — 2026-09-16

## Summary
- **10 verified new leads** (1.3% yield from ~758 candidates)
- **424 total leads** in leads-found.md — verification PASSED (all IDs unique, header/footer consistent)
- **0 test/placeholder IDs** in file
- **0 duplicate IDs** resolved

## Source Breakdown

### Sources WITH Results (4/11)
| Source | Leads | Names | Notable |
|--------|-------|-------|---------|
| cslb_contractors | 3 | Ahmad Rahman, Jennifer Mcconnell, Thuy Truong | All CA; contractor principals; TRUIST/Orange Power Sports/Home24 Bank emails |
| npi_atlanta | 3 | Jennifer Graham, Ashley Cason, Jessica Bonilla | All Johns Creek GA; Nurse Practitioners |
| health-scout | 3 | Lina Benson (SE), Qiang Liu (CN), Gea Bakker (NL) | International healthcare professionals |
| fresno_search | 1 | Judy Xiong | Fresno CA; Nurse Practitioner Family |

### Sources with ZERO Results (7/11)
lslbc_la_contractors, six_state_scraper, atlanta_church_staff, npi_clovis, npi_visalia, npi_fresno_metro, fastexpert_realtor

## Email Quality Analysis
- **CSLB**: ~60%+ name/email mismatches (government domains, bank domains, employer domains not matching individual names)
- **NPI Atlanta**: Near-100% bad email rate (87/100 rejected; 3 passed)
- **Health-scout**: ~97% bad email rate (mostly duplicates, placeholder names, AI-generated garbage)
- **Fresno search**: Near-100% bad email rate (18/19 rejected; 1 passed)

## Key Takeaway
Cycle #1177 confirmed the SQL_FREE_EMAIL_FILTER fix (Cycle #1177 failure → fix → success arc). However, email quality remains a structural issue — most sources yield <2% viable leads. Future cycles should evaluate source continuation vs. budget reallocation.
