# Cycle #1177 Zero Prospects — Session Details

## Date: 2026-09-19

## Outcome
**Zero new prospects found.** All 1,231 candidates rejected by Python-level filters after SQL filter passed.

## Sources Queried (11)
1. cslb_contractors - 100 raw prospects
2. lslbc_la_contractors - 100 raw prospects
3. npi_atlanta - 34 raw prospects
4. six_state_scraper - 26 raw prospects
5. fastexpert_realtor - 29 raw prospects
6. health-scout - 100 raw prospects
7. atlanta_church_staff - 0 results
8. npi_clovis - 10 raw prospects
9. npi_visalia - 19 raw prospects
10. npi_fresno_metro - 3 raw prospects
11. fresno_search - 94 raw prospects

**Total raw prospects: 535** (after SQL filter)

## Rejection Reasons

| Type | Examples |
|------|----------|
| Free email (.net TLDs) | sbcglobal.net, comcast.net, bellsouth.net, verizon.net, earthlink.net, juno.net, cox.net, att.net, ymail.com |
| Corporate join errors | chase.com, theupsstore.com, rgu.us.com, schmidtlaw.com, weststarbank.com |
| Placeholder names | "William L.", "Timothy J.", "Maria Camacho", "Hugo Rosales", "Michael Camacho", "Miguel Macias" |
| Name/email mismatch | "Hugo Rosales" with mayra@ancorr.net, "Alfonso Castro" with al@cfelectricinc.com |

## Database State (people.people)
```sql
-- Non-free records by source (after SQL .com filter)
cslb_contractors: 10,405
lslbc_la_contractors: 1,600
npi_atlanta: 882
six_state_scraper: 590
health-scout: 698
npi_visalia: 171
fresno_search: 1,249
npi_clovis: 127
npi_fresno_metro: 135
npi_visalia: 171
fastexpert_realtor: 90
atlanta_church_staff: 38
```

## Root Cause
The `people.people` table contains many records with:
1. **Free email providers on .net TLDs** - These bypass the SQL `.com` filter but are caught by Python FREE_EMAIL_RE
2. **Placeholder names** - Business/directory names instead of person names
3. **Corporate join errors** - Employer emails attached to contractor records

## Files
- Leads file: 924 entries (0 added this cycle)
- Deployed IDs: 1,231 (file + tracking + blocklist)
- Blocked IDs: 307

## Recommendation
Either clean the `people.people` table (remove free-email .net records and placeholder names) or extend SQL_FREE_EMAIL_FILTER to include .net TLD free providers.