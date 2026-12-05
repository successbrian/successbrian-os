# Dataset Discovery Playbook — Socrata Open Data Portals

How to find new Socrata datasets with REAL person-name + email fields for the General Scout pipeline.

## The Goal

Find datasets where the `name` field is a PERSON (not a business) AND the dataset has an `email` field. These avoid the business-name guard and produce high-quality leads.

## What to Look For

### Person-name fields (good — use these)
- `first_name` + `last_name` (most common)
- `primarycontactname`, `primarycontactpersonname`
- `applicant_name`, `contact_name`
- `fname` + `lname` (Maryland style)
- `displayname` (often "Last, First" — reverse it)
- `name_as_shown_on_your_notary` (Oregon notary)
- `owner_name`, `principle_contact`

### Business-name fields (bad — avoid these)
- `business_name` (CT contractor DB — 100% business entities)
- `company_name` (NY DBE — 100% business entities)
- `orgname` (Delaware water well)
- `vendor_name` (Texas vendor list)

### Email fields (good — use these)
- `email`, `email_address`
- `primarycontactemail`
- `vendoremail` (procurement portals)
- `email1`, `companyemailaddress`
- `business_email_address`

## Discovery Workflow

### Step 1: Browse Socrata catalog for a portal

```bash
# For each state/portal, search for email-bearing datasets
curl 'https://data.<state>.gov/api/catalog/v1?q=<keyword>&domains=data.<state>.gov&limit=20'
```

Useful keywords: `real estate`, `license`, `realtor`, `broker`, `notary`, `professional`, `contractor`, `health professional`, `childcare`, `barber`, `cosmetology`, `chiropractor`, `physical therapist`, `electrician`, `plumber`, `insurance`, `appraiser`, `salesperson`, `agent`.

### Step 2: Verify dataset fields

```bash
# Check if dataset has both person-name and email fields
curl 'https://data.<state>.gov/resource/<dataset_id>.json?$limit=2'
```

Look for at least one person-name field AND one email field. If both are present, proceed.

### Step 3: Check total record count

```bash
curl 'https://data.<state>.gov/resource/<dataset_id>.json?$limit=1&$select=count(*)'
```

This tells you the true size of the dataset. Use this to set `row_limit` correctly (avoid the partial-drain pitfall).

### Step 4: Test sample

```bash
# Fetch 5-10 rows to verify field structure
curl 'https://data.<state>.gov/resource/<dataset_id>.json?$limit=10'
```

Check that:
- Names are real people (not LLCs, Inc, etc.)
- Emails are personal or business contacts (not .gov agency staff)
- Emails are diverse (not all the same domain)

### Step 5: Add to script

Add the dataset to the appropriate `general_scout_licensing_*.py` script:

```python
("data.<state>.gov", "<dataset_id>", "<name_field_a>", "<name_field_b>", "<email_field>", "<label>", <row_limit>),
```

Also add to `SOURCE_URLS`:
```python
"<label>": "https://data.<state>.gov/resource/<dataset_id>",
```

## Working Portals (verified Aug 2026)

| Portal | Datasets Found | Notes |
|--------|----------------|-------|
| data.texas.gov | TX Notary (gmd3-bnrd), TX DIR Coop (vipt-h4ye), TX Vendor (dw25-6md2) | Notary is 571K records — biggest single yield |
| data.delaware.gov | DE Notary (m934-wp3t), DE Wastewater (8 classes), DE Awarded Vendors (h9bb-iyu6) | displayname is "Last, First" — reverse it |
| data.illinois.gov | IL Asbestos (duif-eqac) | first_name + last_name + email |
| opendata.maryland.gov | MD Vet Techs (nwdn-9ay4), MD Nutrient Consultants (gyxv-yht2) | MD uses fname/lname (not first_name/last_name) |
| data.oregon.gov | OR Notary (m934-wp3t) | name_as_shown_on_your_notary is the full name in one field |
| data.wa.gov | WA DCYF Childcare (was8-3ni8) | primarycontactpersonname + primarycontactemail |
| data.nj.gov | NJ SAVI (tfhb-8beb), NJ Certified by Zip (8anu-hsjm) | contact_name + email_address |
| data.nola.gov | NOLA STR (en36-xvxg), NOLA DBE (q42h-ptn2) | NOLA DBE has owner_first + owner_last |
| internal-data.ct.gov | CT Contractors (2huz-35d5) | business_name — NOT a person-name field, but high yield |
| datahub.austintexas.gov | Austin SBE (uxwx-55kj) | principle_contact + email |

## Dead Ends (do not re-try)

These datasets have NO email column or only business-name fields:
- CO Current Notaries (k4uv-yvnk), DE Notaries (q8dr-mj6p) — no email
- NY Active RE Salespersons/Brokers/Appraisers — name+business address only
- CO Real Estate Professionals (4zse-6bnw), CO Pro/Occ Licenses (7s5z-vewr) — no email
- Denver STR (f3vc-vat3), Norfolk STR (7mjv-xiqs), Nashville STR — address/name only
- WA L&I Contractor Principal (4xk5-x9j6) — no email
- NYC Recent Contract Awards, LA RAMP — contact_name+email are .gov agency staff

## Government-Domain Filter

Procurement/vendor portals expose BOTH vendor emails (correct audience) and county staff emails (wrong audience). Filter government domains with a regex:

```python
GOV_DOMAIN_RE = re.compile(
    r'\.(gov|mil)$'                 # federal + most state/county
    r'|\.(state|county|cityof)\.'   # state.xx / county.xx / cityof.xx mid-domain
    r'|\.[a-z]{2}\.us$'             # state gov second-level .us (md.us, va.us, ...)
    r'|\.gov\.[a-z]{2}$'            # .gov.uk style
)
```

A naive `endswith(('.gov', '.mil', '.state.', '.county.', '.cityof'))` tuple silently lets `state.md.us`/`county.md.us` through because those are mid-domain, not suffixes.

## Pro Tips

1. **Use the catalog search** (`api/catalog/v1?q=<keyword>&domains=<domain>&limit=20`) — much faster than browsing the Socrata UI
2. **Check field names carefully** — `fname` vs `first_name` vs `firstName` matter
3. **Test with `$limit=10` first** — verify the data structure before fetching thousands of rows
4. **Set `row_limit` to the true count** — avoid the partial-drain pitfall
5. **Add a `$where` filter** like `email IS NOT NULL` to skip rows with no email
6. **Reverse "Last, First" names** — many Socrata datasets use this format
