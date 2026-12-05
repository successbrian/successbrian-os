# Licensing Datasets — General Scout

Socrata open data endpoints configured for STR license registries & professional licensing boards.

## Configured Datasets (5)

| Label | Domain | Dataset ID | Name Fields | Email Field | Row Limit | Records Found (Aug 26) | Status |
|-------|--------|------------|-------------|-------------|-----------|------------------------|--------|
| tx-notary | data.texas.gov | gmd3-bnrd | first_name + last_name | email_address | 5,000 | 3,888 | Exhausted (571K total) |
| il-asbestos | data.illinois.gov | kt5u-9dcu | contractor_name | email | 2,000 | 97 | Exhausted (151 total) |
| or-notary | data.oregon.gov | m934-wp3t | name_as_shown_on_your_notary | email_address | 2,000 | 159 | Exhausted (178 total) |
| nola-nstr | data.nola.gov | 2ei9-wqw2 | owner | operator_email | 2,000 | 1,159 | Exhausted (1,165 total) |
| nola-str-apps | data.nola.gov | en36-xvxg | contact_name | contact_email | 5,000 | 3,995 | Exhausted (38,679 total, full sweep 08-27) |

## Field Mappings

```python
# Texas Notary
name_field_a = "first_name"
name_field_b = "last_name"
email_field = "email_address"

# Illinois Asbestos
name_field_a = "contractor_name"
name_field_b = None
email_field = "email"

# Oregon Notary
name_field_a = "name_as_shown_on_your_notary"
name_field_b = None
email_field = "email_address"

# NOLA Non-Commercial STR
name_field_a = "owner"
name_field_b = None
email_field = "operator_email"

# NOLA STR Applications
name_field_a = "contact_name"
name_field_b = None
email_field = "contact_email"
```

## Expansion Targets (Priority Order)

### High-Yield STR Registries
| City/County | Socrata Domain | Notes |
|-------------|----------------|-------|
| Austin, TX | data.austintexas.gov | STR licenses, short-term rental permits |
| Denver, CO | data.denver.gov | Short-term rental licenses |
| Seattle, WA | data.seattle.gov | STR operator licenses |
| Portland, OR | data.portlandoregon.gov | Short-term rental permits |
| San Diego, CA | data.sandiego.gov | STR permits |
| Phoenix, AZ | data.phoenix.gov | Short-term rental licenses |
| Nashville, TN | data.nashville.gov | STR permits |
| Miami, FL | data.miamidade.gov | Vacation rental licenses |
| Charleston, SC | data.charleston-sc.gov | STR permits |
| Savannah, GA | data.savannahga.gov | Short-term rental licenses |

### Professional Licensing Boards (High Email Rates)
| Board | State | Socrata Domain | Likely Dataset Keywords |
|-------|-------|----------------|------------------------|
| Contractor License Board | CA | data.ca.gov | "contractor license", "CSLB" |
| Real Estate License | FL | data.florida.gov | "real estate license", "broker" |
| Cosmetology Board | TX | data.texas.gov | "cosmetology", "barber" |
| Electrician License | WA | data.wa.gov | "electrician license" |
| Plumber License | CO | data.colorado.gov | "plumber license" |
| HVAC License | AZ | data.az.gov | "HVAC license" |
| Notary Public | Multiple | Various | "notary public", "notary commission" |
| Insurance Agent | Multiple | Various | "insurance agent license" |
| Mortgage Loan Originator | Multiple | Various | "MLO license", "mortgage license" |

## Add New Dataset Template

```python
(
    "domain.gov",           # Socrata domain
    "dataset-id",           # Dataset identifier from URL
    "name_field_a",         # Primary name field
    "name_field_b",         # Secondary name field (or None)
    "email_field",          # Email field name
    "label",                # Short label for source_url mapping
    5000                    # Row limit (max rows to fetch)
),
```

Then add to SOURCE_URLS:
```python
"label": "https://domain.gov/resource/dataset-id",
```

## Exhaustion Criteria
- **Fully exhausted:** Records found ≈ total dataset size (TX Notary, IL Asbestos, OR Notary, NOLA NSTR)
- **Partially exhausted:** Records found < row_limit but > 0 (NOLA STR Apps — 3,995/5,000 limit, 38,679 total)
- **Untapped:** Not yet configured

## Email Quality Notes
- **TX Notary:** Mix of personal (gmail/yahoo) and business domains — both valid
- **IL Asbestos:** Mostly business emails (contractor companies)
- **OR Notary:** Mostly personal emails
- **NOLA NSTR:** Business emails (STR operators)
- **NOLA STR Apps:** Business emails (applicants/agents)

All pass role-prefix filter (info@, admin@, contact@, etc. skipped).

## New Datasets Added Aug 27 (batch #4 — vendor/procurement/DBE directories) — now DRAINED

Found via Socrata global catalog search (`api.us.socrata.com/api/catalog/v1?q=<vendor|contractor|...> email`).
All publish a real `vendoremail`/`email_address`/`email` contact field. Montgomery County also
exposes `buyeremail`/`cadminemail` (county staff, `.gov`) alongside `vendoremail` (the vendor —
correct audience) — **select only the vendor email field AND filter government domains out**
(wrong audience, same lesson as NYC/LA). **+4,512 net-new inserts** this run.

### Government-domain filter (procurement/vendor datasets) — gotcha

Procurement portals expose BOTH `vendoremail` (vendor) and `buyeremail`/`cadminemail` (county
procurement staff). A naive suffix check **misses state/county `.us` domains** because they are
mid-domain, not suffixes:

```python
# WRONG — endswith((".gov", ".mil", ".state.", ".county.", ".cityof")) lets these through:
#   buyer@state.md.us      (domain = "state.md.us", ends ".us" not ".state.")
#   x@foo.county.md.us     (".county." is mid-domain)

# RIGHT — regex catches suffix .gov/.mil, mid-domain .state./.county./.cityof., and .XX.us:
GOV_DOMAIN_RE = re.compile(
    r'\.(gov|mil)$'                 # federal + most state/county
    r'|\.(state|county|cityof)\.'   # state.xx / county.xx / cityof.xx mid-domain
    r'|\.[a-z]{2}\.us$'             # state gov second-level .us (md.us, va.us, ...)
    r'|\.gov\.[a-z]{2}$'            # .gov.uk style
)
def _is_gov_domain(domain):
    return bool(GOV_DOMAIN_RE.search(domain))
```

Real vendor domains that must SURVIVE the filter (verified): `neural-movement.com`,
`citiroof.com`, `makomlife.org`, `1240performance.com`, `w-arch.com`, `cwcsi.com`, `yahoo.com`.
Leak-audit after insert: `0` government emails landed.

| Label | Domain | Dataset ID | Name Field | Email Field | Count | Inserts |
|-------|--------|------------|------------|-------------|-------|---------|
| montgomery-contracts | data.montgomerycountymd.gov | vmu2-pnrc | `vendorcontact` | `vendoremail` | 2,377 | ~1,877 |
| montgomery-construction | data.montgomerycountymd.gov | 6dgp-mw2q | `vendorcontact` | `vendoremail` | 48 | ~1 |
| montgomery-nonprofit | data.montgomerycountymd.gov | t7r4-emfc | `vendorcontact` | `vendoremail` | 507 | ~44 |
| nj-certified-byzip | data.nj.gov | 8anu-hsjm | `contact_name` | `email_address` | 9,236 | ~8,306 |
| nj-outofstate | data.nj.gov | yiaw-wr5c | `contact_name` | `email_address` | 459 | ~410 |
| nola-dbe-directory | data.nola.gov | q42h-ptn2 | `owner_first`+`owner_last` | `email` | 626 | ~583 |
| austin-sbe | datahub.austintexas.gov | uxwx-55kj | `principle_contact` | `email` | 128 | ~109 |
| ny-dbe | data.ny.gov | pfeu-dsx6 | `company_name` | `email` | 2,262 | ~1,936 |
| chicago-veteran | data.cityofchicago.org | czzw-ymcb | `primary_owner_first_name`+`primary_owner_last_name` | `email` | 55 | ~44 |

- Montgomery `mytb-swri` (Contracts-API) is a duplicate of `vmu2-pnrc` (same 2,377 rows) — use one.
- Montgomery `mh7n-3kmr` (procurement) returned 0 rows — dead.
- `nj-certified-byzip` was the big win (~8.3K) — distinct from drained NJ SAVI (`tfhb-8beb`) despite same schema.

### Next expansion targets (still unprobed — likely email-bearing)
- Remaining NJ certified-business slices: `5n3p-2aua` (by town), and other SAVI mirrors.
- Other states' DBE/certified-business directories mirroring NY `pfeu-dsx6` and NOLA `q42h-ptn2`.
- County procurement portals that expose a *vendor* email (not buyer/county email): probe
  `data.montgomerycountymd.gov` neighbors (Arlington, Fairfax, Prince George's) via the same
  `vendoremail`+`vendorcontact` field pattern.
- Search pattern that works: `api.us.socrata.com/api/catalog/v1?q=<certified business|vendor|contractor|DBE|procurement> email`.

## New Datasets Added Aug 27 (batch #5 — CT contractors + supplier diversity) — now DRAINED

**+272,587 net-new inserts** — the single biggest licensing win to date, led by the CT
contractor database (413K email-bearing rows). Script: `general_scout_licensing_batch5_0827.py`.

| Label | Domain | Dataset ID | Name Field | Email Field | Count | Inserts |
|-------|--------|------------|------------|-------------|-------|---------|
| ct-contractors | internal-data.ct.gov | 2huz-35d5 | `business_name` | `business_email_address` | ~398K valid | ~271,806 |
| de-supplier-diversity | data.delaware.gov | 8dxf-6ahp | `primarycontactname` | `email` | 693 | ~598 |
| de-small-business | data.delaware.gov | gexk-vfam | `primarycontactname` | `email` | 380 | ~16 (overlaps 8dxf-6ahp) |
| cambridge-diversity | data.cambridgema.gov | 2b3j-9kdn | `name` | `email` | 117 | ~116 |
| md-nutrient-consultants | opendata.maryland.gov | gyxv-yht2 | `first_name`+`last_name` | `email` | 52 | ~51 |

### Lessons (batch #5)
- **CT contractor DB (`internal-data.ct.gov/2huz-35d5`)** is the highest-yield single source
  found: 424,573 total rows, 413,582 with `business_email_address` (mostly firstname@business.com —
  real B2B contacts, not role accounts). Emails are business domains, so use the full
  (non-personal-domain) filter with only role-prefix + gov-domain blocking.
- **`$limit` up to 50,000 works on Socrata** — draining 413K rows took ~9 requests instead of
  ~414. Use `ROWS_PER_PAGE = 50000` for large datasets; the previous 1000/page assumption wastes
  ~15 min. Small portals cap lower but return what they can.
- **`primarycontactname` is the person, `name` is the company** — for DE supplier-diversity
  datasets, select `primarycontactname` (a real human) over `name` (the LLC).
- **Discovery pattern:** `api.us.socrata.com/api/catalog/v1?ids=<id>` returns `metadata.domain`
  (NOT top-level `domain`, which is empty). The resource `parent_fxf` field reveals derived
  views — e.g. NJ `5n3p-2aua` (Certified Businesses by Town) is a child of already-drained
  `tfhb-8beb`/`8anu-hsjm`, so skip it. `type: chart` + `backend: nbe` = derived chart view.
- **Dead domains:** `coa-internal.demo.socrata.com` (demo portal, skip), `www.data.act.gov.au`
  (Australia ACT — wrong geography, no email).

## New Datasets Added Aug 27 (vendor-directory expansion) — now DRAINED

Discovered via Socrata global catalog search (`api.us.socrata.com/api/catalog/v1?q=...`)
and `/<portal>/data.json`. **Key lesson: most licensing/STR datasets have NO email
column** — the yield comes from *vendor/certified-business directories* and specific
board directories that publish a real `email`/`email_address`/`companyemailaddress` field.

| Label | Domain | Dataset ID | Name Field | Email Field | Count | Inserts |
|-------|--------|------------|------------|-------------|-------|---------|
| de-wastewater-class-a..i (8 classes) | data.delaware.gov | e85m-bsca, cud4-7kqx, hcsm-87ys, s3gu-gt88, 376h-4rq3, m69e-cqtm, vimx-zy8r, jt3k-zqam | `displayname` ("Last, First" → reverse) | `companyemailaddress` | ~608 | ~250 |
| de-water-well-contractors | data.delaware.gov | 2dnk-irgr | `orgname` | `emailaddress` | 112 | ~86 |
| de-awarded-vendor-contacts | data.delaware.gov | h9bb-iyu6 | `contact1` | `email1` | 2,777 | ~1,920 |
| il-asbestos-professionals | data.illinois.gov | duif-eqac | `first_name`+`last_name` | `email` | 1,525 | ~764 |
| nj-savi-vendors | data.nj.gov | tfhb-8beb | `contact_name` | `email_address` | 9,695 | ~8,730 |
| tx-dir-coop-contracts | data.texas.gov | vipt-h4ye | `vendor_contact` | `vendor_contact_email` | 5,144 | ~780 |
| tx-vendor-list | data.texas.gov | dw25-6md2 | `vendor_name` | `email` | 1,050 | ~848 |

### DE on-site-wastewater class field mapping
- `displayname` is `"Last, First"` (e.g. `Austin, David`) — reverse to `"First Last"` before insert.
- `companyemailaddress` holds PERSONAL emails (gmail/aol) despite the name — treat as individual leads.
- Skip the parent dataset `56uc-mvju` (it's the union of classes, 608 rows with duplicates).

### DEAD ENDS probed (NO email column — do not re-try)
- CO Current Notaries (`k4uv-yvnk`), DE Notaries (`q8dr-mj6p`) — no email, just name+commission.
- NY Active RE Salespersons/Brokers/Appraisers (`yg7h-zjbf`, `i8hd-gucs`, `9twf-9yig`, `3nr4-s9yt`) — name+business address only.
- CO Real Estate Professionals (`4zse-6bnw`), CO Pro/Occ Licenses (`7s5z-vewr`) — no email.
- Denver STR (`f3vc-vat3`), Norfolk STR (`7mjv-xiqs`), Nashville STR — address/name only, no email.
- WA L&I Contractor Principal (`4xk5-x9j6`) — no email.
- NYC Recent Contract Awards (`qyyg-4tf5`, 53K) & LA RAMP (`h8mw-iegk`, 7.3K) — `contact_name`+`email` are CITY-AGENCY (.nyc.gov/.lacity.org) procurement officers, NOT vendors. SKIP (government employees, wrong audience).

### Next expansion targets (vendor/certified-business directories w/ email, unprobed)
- Montgomery County MD contracts/procurement (`data.montgomerycountymd.gov` — `Contracts`, `Procurement`, `Construction Contracts`)
- Cincinnati Business Opportunities (`data.cincinnati-oh.gov/pid3-z56k`)
- Other states' "certified business" / "vendor contact" directories mirroring NJ SAVI.
- Search pattern that works: `api.us.socrata.com/api/catalog/v1?q=<vendor|notary|contractor|real estate|insurance> email`.