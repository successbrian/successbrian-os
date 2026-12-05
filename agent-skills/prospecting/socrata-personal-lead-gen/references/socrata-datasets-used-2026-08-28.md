# Socrata Datasets Used in Session 2026-08-28

The following Socrata datasets were processed by the `general-scout:licensing-board` lead generation script (batch9_0828.py) during the 2026-08-28 session. Each entry shows the domain, dataset ID, name fields, email field, label, and approximate row count.

## TX CACFP Centers (Undrained)
- data.texas.gov / 8rqi-6nkw
  - Fields: ceadministratorfirstname, ceadministratorlastname, ceadministratoremail
  - Label: tx-cacfp-center-8rqi
  - Approx rows: 12,000

- data.texas.gov / 9585-asdn
  - Fields: ceadministratorfirstname, ceadministratorlastname, ceadministratoremail
  - Label: tx-cacfp-center-9585
  - Approx rows: 11,000

- data.texas.gov / mjnz-xwcy
  - Fields: ceadministratorfirstname, ceadministratorlastname, ceadministratoremail
  - Label: tx-cacfp-center-mjnz
  - Approx rows: 10,500

- data.texas.gov / gxdu-rsbb
  - Fields: ceadministratorfirstname, ceadministratorlastname, ceadministratoremail
  - Label: tx-cacfp-center-gxdu
  - Approx rows: 10,000

- data.texas.gov / fiuw-37jg
  - Fields: ceadministratorfirstname, ceadministratorlastname, ceadministratoremail
  - Label: tx-cacfp-center-fiuw
  - Approx rows: 10,000

- data.texas.gov / shjz-5r49
  - Fields: ceadministratorfirstname, ceadministratorlastname, ceadministratoremail
  - Label: tx-cacfp-center-shjz
  - Approx rows: 10,500

- data.texas.gov / wfet-4eiw
  - Fields: ceadministratorfirstname, ceadministratorlastname, ceadministratoremail
  - Label: tx-cacfp-center-wfet
  - Approx rows: 10,000

## TX CACFP Day Care Homes (Undrained) – note field typos
- data.texas.gov / ux5j-isg4
  - Fields: sitecontactfirstname, sitcontactlastname, ceadministratoremail
  - Label: tx-cacfp-dch-ux5j
  - Approx rows: 5,000

- data.texas.gov / u3xf-ey9y
  - Fields: sitecontactfirstname, sitcontactlastname, ceadministratoremail
  - Label: tx-cacfp-dch-u3xf
  - Approx rows: 6,500

- data.texas.gov / w3xz-zgcf
  - Fields: sitecontactfirstname, sitcontactlastname, ceadministratoremail
  - Label: tx-cacfp-dch-w3xz
  - Approx rows: 4,500

- data.texas.gov / n8ax-73d4
  - Fields: sitecontactfirstname, sitcontactlastname, ceadministratoremail
  - Label: tx-cacfp-dch-n8ax
  - Approx rows: 3,200

- data.texas.gov / 57ze-riwq
  - Fields: sitecontactfirstname, sitcontactlastname, ceadministratoremail
  - Label: tx-cacfp-dch-57ze
  - Approx rows: 6,000

- data.texas.gov / pgyj-5euh
  - Fields: sitecontactfirstname, sitcontactlastname, ceadministratoremail
  - Label: tx-cacfp-dch-pgyj
  - Approx rows: 5,500

- data.texas.gov / eyah-a2pn
  - Fields: sitecontactfirstname, sitcontactlastname, ceadministratoremail
  - Label: tx-cacfp-dch-eyah
  - Approx rows: 4,000

- data.texas.gov / tsj3-d5bi
  - Fields: sitecontactfirstname, sitcontactlastname, ceadministratoremail
  - Label: tx-cacfp-dch-tsj3
  - Approx rows: 3,800

- data.texas.gov / mrs3-qzeu
  - Fields: sitecontactfirstname, sitcontactlastname, ceadministratoremail
  - Label: tx-cacfp-dch-mrs3
  - Approx rows: 4,200

- data.texas.gov / xcvs-4au5
  - Fields: sitecontactfirstname, sitcontactlastname, ceadministratoremail
  - Label: tx-cacfp-dch-xcvs
  - Approx rows: 4,200

- data.texas.gov / ub2y-4i6h
  - Fields: sitecontactfirstname, sitcontactlastname, ceadministratoremail
  - Label: tx-cacfp-dch-ub2y
  - Approx rows: 3,000

## Other High‑Value
- data.pa.gov / ajn5-kaxt
  - Fields: responsible_person_first, responsible_person_last, facility_email
  - Label: pa-childcare-facility
  - Approx rows: 7,500

- data.montgomerycountymd.gov / 5avi-k6sb
  - Fields: contact_first_name, contact_last_name, email_address
  - Label: montgomery-childcare-orgs
  - Approx rows: 25

## Notes
- All datasets were queried with `$limit=50000` and paginated via `$offset` until fewer than limit rows were returned.
- Email filtering: only rows where the email field IS NOT NULL were requested (via `$where` clause where supported).
- The script applied in‑memory dedup and relied on the DB trigger `lead_scraper.guard_oliabo_leads_insert` for business‑name poison guard and duplicate guards.