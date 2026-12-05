# TX CACFP DCH Dataset Field Mapping

Correct field pairings for data.texas.gov CACFP Day Care Home datasets. ALWAYS use ceadministrator* name fields with ceadministratoremail. NEVER use sitecontact* names with ceadministratoremail - different people.

## Field Groups

ADMIN (USE THIS): ceadministratorfirstname + ceadministratorlastname + ceadministratoremail - CACFP director/administrator
SITE CONTACT (DO NOT PAIR): sitecontactfirstname + sitecontactlastname - no email field in dataset

## Unscraped DCH Datasets (Sep 18, 2026)

w3xz-zgcf, eyah-a2pn, tsj3-d5bi, mrs3-qzeu, xcvs-4au5, ub2y-4i6h - all confirmed NOT in DB at run time. Corrected run: 18,984 personal leads total, 0 INSERTED (all deduped from 535K+ licensing board pool).

## Institutional Domains (REJECT)
.edu, .org, .net (mostly TX school districts), .mil (military bases)

## Verification Query
SELECT source_url FROM lead_scraper.oliabo_leads WHERE source_url LIKE '%data.texas.gov%' GROUP BY source_url ORDER BY source_url;
