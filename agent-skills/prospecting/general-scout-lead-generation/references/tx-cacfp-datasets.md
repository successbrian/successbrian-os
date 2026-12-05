# TX CACFP Datasets — General Scout (2026-08-28)

## Discovered & Verified: TX CACFP Centers (7 datasets, all undrained as of 2026-08-28)

All have 100% email fill rate. Each dataset is a different school-year cohort. Use `ceadministratorfirstname` + `ceadministratorlastname` + `ceadministratoremail` for all three fields.

### TX CACFP Centers (school nutrition directors + contacts)

| Dataset ID | Program Year | Rows | Insert Yield |
|-----------|-------------|------|--------------|
| `8rqi-6nkw` | 2019-2020 | 11,572 | ~1,141 |
| `9585-asdn` | 2020-2021 | 10,876 | ~1,019 |
| `mjnz-xwcy` | 2021-2022 | 10,192 | ~933 |
| `gxdu-rsbb` | 2022-2023 | 9,615 | ~1,179 |
| `fiuw-37jg` | 2023-2024 | 9,789 | ~1,088 |
| `shjz-5r49` | 2024-2025 | 10,309 | ~1,069 |
| `wfet-4eiw` | 2025-2026 | 9,548 | ~1,205 |

**Total potential:** ~81,000 rows, ~7,600 unique leads.

All use these exact fields:
- `ceadministratorfirstname` — director's first name
- `ceadministratorlastname` — director's last name
- `ceadministratoremail` — director's email (100% fill, mix of personal and school ISD domains)

## TX CACFP Day Care Homes (11 datasets — PARTIALLY BROKEN)

Each dataset is a different school-year cohort. **PROBLEM: 7 of 11 have a field-name typo bug in the Socrata API.**

### Working Datasets (4)

| Dataset ID | Year | Rows | Note |
|-----------|------|------|------|
| `ux5j-isg4` | 2015-2016 | 4,791 | sitecontactfirstname + sitcontactlastname + ceadministratoremail |
| `57ze-riwq` | 2021-2022 | 5,775 | sitecontactfirstname + sitcontactlastname + ceadministratoremail |
| `pgyj-5euh` | 2023-2024 | 5,273 | sitecontactfirstname + sitcontactlastname + ceadministratoremail |
| *(more year variants)* | | | |

### Broken Datasets (7 — field name typo)

These return `HTTP 400 Bad Request` when selecting `sitcontactlastname` because the actual column name is `sitecontactlastname` (correct spelling):

```
u3xf-ey9y, w3xz-zgcf, n8ax-73d4, eyah-a2pn, tsj3-d5bi, mrs3-qzeu, xcvs-4au5, ub2y-4i6h
```

**Root cause:** The Socrata column is named `sitecontactlastname` but the data has inconsistent field naming. The workaround is to NOT use `$select` for these — fetch all columns and extract the correct field dynamically. Alternatively, use `sitecontactfirstname` + `sitecontactlastname` (correct spelling) in the `$select`.

**Verified working URL pattern for broken ones:**
```python
# WRONG (400):
params = {'$select': 'sitecontactfirstname,sitcontactlastname,ceadministratoremail', ...}

# RIGHT (use full field name):
params = {'$select': 'sitecontactfirstname,sitecontactlastname,ceadministratoremail', ...}
```

## Script Template for TX CACFP

```python
# TX CACFP Centers
DATASETS_CACFP_CENTERS = [
    ("data.texas.gov", "8rqi-6nkw",  "ceadministratorfirstname", "ceadministratorlastname", "ceadministratoremail", "tx-cacfp-center-8rqi", 12000),
    ("data.texas.gov", "9585-asdn",  "ceadministratorfirstname", "ceadministratorlastname", "ceadministratoremail", "tx-cacfp-center-9585", 11000),
    ("data.texas.gov", "mjnz-xwcy",  "ceadministratorfirstname", "ceadministratorlastname", "ceadministratoremail", "tx-cacfp-center-mjnz", 10500),
    ("data.texas.gov", "gxdu-rsbb",  "ceadministratorfirstname", "ceadministratorlastname", "ceadministratoremail", "tx-cacfp-center-gxdu", 10000),
    ("data.texas.gov", "fiuw-37jg",  "ceadministratorfirstname", "ceadministratorlastname", "ceadministratoremail", "tx-cacfp-center-fiuw", 10000),
    ("data.texas.gov", "shjz-5r49",  "ceadministratorfirstname", "ceadministratorlastname", "ceadministratoremail", "tx-cacfp-center-shjz", 10500),
    ("data.texas.gov", "wfet-4eiw",  "ceadministratorfirstname", "ceadministratorlastname", "ceadministratoremail", "tx-cacfp-center-wfet", 10000),
]

# TX CACFP Day Care Homes — use sitecontactfirstname + sitecontactlastname
DATASETS_CACFP_DCH = [
    ("data.texas.gov", "ux5j-isg4",  "sitecontactfirstname", "sitecontactlastname", "ceadministratoremail", "tx-cacfp-dch-ux5j", 5000),
    ("data.texas.gov", "57ze-riwq",  "sitecontactfirstname", "sitecontactlastname", "ceadministratoremail", "tx-cacfp-dch-57ze", 6000),
    ("data.texas.gov", "pgyj-5euh",  "sitecontactfirstname", "sitecontactlastname", "ceadministratoremail", "tx-cacfp-dch-pgyj", 5500),
]

# For the BROKEN DCH datasets, use fallback to ceadministratorfirstname/lastname:
# Extract both sitecontactfirstname + sitecontactlastname AND ceadministratorfirstname + ceadministratorlastname.
# Prefer sitecontact when available; fall back to ceadministrator.
```

## Discovery Method

Found via Socrata global catalog:
```bash
curl "https://api.us.socrata.com/api/catalog/v1?q=cacfp%20center%20email&only=datasets&limit=30"
```

Then probe each candidate with:
```bash
curl "https://data.texas.gov/resource/<dataset_id>.json?\$limit=1"
```

Look for `ceadministratorfirstname`, `ceadministratorlastname`, `ceadministratoremail` trio.

## Next Expansion Targets

- Remaining DCH datasets with corrected field names (probe `sitecontactfirstname` + `sitecontactlastname` instead of the typo)
- PA childcare `data.pa.gov/ajn5-kaxt` — `responsible_person_first` + `responsible_person_last` + `facility_email` (7,455 rows, 95% email fill, mostly personal domains)
- Montgomery County MD childcare `data.montgomerycountymd.gov/5avi-k6sb` — `contact_first_name` + `contact_last_name` + `email_address` (19 rows, 95% fill)
