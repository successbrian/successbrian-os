# TX Notary Dataset Quality Assessment — Sep 20, 2026

## Dataset
- **Source**: `data.texas.gov/resource/gmd3-bnrd.json` (TX Notary Public licenses)
- **Records**: 575,021 total
- **Fields**: `notary_id`, `first_name`, `last_name`, `effective_date`, `expire_date`, `address`, `email_address`, `surety_company`, `agency`
- **Previous DB source**: `general-scout:tx-ed-contacts` (4,032 records from a different dataset)

## Quality Assessment Results
- **53 leads inserted** via `general-scout:tx-notary` source tag
- **Only 2 had personal domains** (ym.com, hotmail.com) — **3.8% personal email rate**
- **51 were corporate/service emails**: law firms, CPA firms, banks, insurance companies, title companies, government agencies
- **Shared email pattern**: `service@kaufmanso.com` used by 25+ different people; `service@missioncriticalprocess.com`, `service@hhughescpa.com`, etc.
- **Malformed emails in dataset**: Many contained spaces, commas, slashes, or double-at-signs (e.g., `"tammy.henderson@ bankencore.com"`, `"mariah.garza22@dfps/texas.gov"`, `"mpage103@@gmail.com"`)
- **Guard failure**: Business-name guard and email validator both failed to catch these because:
  1. Names were valid person names (Shadell Sedillo, Holly Cain, Oluwafemi Afilaka, etc.)
  2. Email regex used `re.search()` (substring match) not `re.fullmatch()` — matched `dell@ntauw.org` from `"ao'dell@ntauw.org"`
  3. No corporate domain blocklist existed for `lawfirm`, `cpa`, `llc`, `title`, `bank`, `insurance`, `realty`, `attorney`, `legal`

## Root Cause
1. **Email validation bug**: `_valid_email()` used `re.search()` instead of `re.fullmatch()` or `re.match()` with anchors, allowing substring matches of malformed emails
2. **Missing corporate domain blocklist**: Script's `BAD_EMAIL_HOST_DOMAINS` blocklist only had podcast hosting domains; no corporate/domain patterns
3. **Guard passes valid person names with business emails**: The name validation correctly identifies them as people, but the email is a business contact, not personal

## Verdict: POISONED DATASET
**Do not use TX Notary (gmd3-bnrd) for Oliabo pipeline.** The dataset contains valid person names but corporate/business emails that will poison the Oliabo/holehe pipeline with non-contactable addresses.

## Required Fixes
1. Change `re.search()` to `re.fullmatch()` or add `^...$` anchors in `_valid_email()`
2. Add corporate domain patterns to `BAD_EMAIL_HOST_DOMAINS`: `lawfirm`, `cpa`, `llc`, `ltd`, `llp`, `pc`, `title company`, `abstract`, `law`, `bank`, `insurance`, `realty`, `attorney`, `legal`, `cpa`
3. Add cross-check: if email domain has 25+ distinct full_names in DB, flag as shared email

## Scripts Created
- `/home/successbrian/scripts/gs_tx_notary_sep20.py` — TX Notary scraper (terminated early due to quality issues)
- `/home/successbrian/scripts/gs_licensing_board_sep20.py` — Licensing board scraper (not run)
- `/home/successbrian/scripts/check_licensing_portals.py` — Socrata portal discovery script