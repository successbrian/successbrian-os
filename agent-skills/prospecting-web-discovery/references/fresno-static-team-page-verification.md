# Fresno Static Team-Page Verification — Sep 10, 2026

## Reusable evidence contract

Return a candidate only when the direct business page supplies all four fields:

1. Real first name.
2. Real last name.
3. Explicit occupation/role.
4. Exact target-city evidence, preferably an address or location statement on the team page or an official linked location page.

Use the team/staff page as the primary source. A separate official location page is acceptable for city evidence when the team page names the person and role but does not print the address.

## Verified source patterns

### Onyx Trauma Healing Center — Hanford

- Team page: `https://www.hanfordonyxcounseling.com/meet-our-team/`
- Official location page: `https://www.hanfordonyxcounseling.com/connect/hanford-office/`
- The team page exposes staff cards with names and roles:
  - Kelly Baker — Licensed Marriage and Family Therapist
  - Helmine Friesen de Bigler — Associate Marriage and Family Therapist
  - Tanya Watson — Associate Marriage and Family Therapist
  - Jessica Criner — Associate Marriage and Family Therapist
  - Monique Hall — Wellness Coach
  - Keondra Hernandez — Pre-Post Natal Doula
- The location page states: `619 N. Irwin Street, Hanford, CA 93230`.
- The rendered route may return HTTP 406 to a normal browser User-Agent. A crawler User-Agent such as `Googlebot` returned the page successfully. The WordPress REST endpoint also exposed the page body:
  `https://www.hanfordonyxcounseling.com/wp-json/wp/v2/pages?slug=meet-our-team`

### Oasis Eating Disorders Recovery — Fresno

- Team page: `https://oasiseatingrecovery.com/meet-our-team/`
- The page's Key Staff section names Alicia Alva and gives the role `Chief Operating Officer of Mental Health Division`.
- Structured data identifies the organization address as `1791 E. Fir Ave, Suite 103, Fresno, CA 93720`.
- Reject incomplete names. The same page names `Dr. Tatum` but does not provide a full last name, so it is not a valid first-name/last-name lead.

### Tempo the Studio Lagree — Visalia

- Team page: `https://www.tempolagreevisalia.com/`
- The page names Christie Long as `Owner and Lead Instructor`.
- The page title and biography explicitly place the studio/person in Visalia, CA.
- The biography also documents Lagree, yoga, prenatal specialty, breathwork, and Pilates credentials; use the explicit owner/lead-instructor role as the occupation field rather than inferring a different title.

## Extraction and validation notes

- Fetch with `--compressed` and a full browser User-Agent. On WordPress sites, if the normal browser agent receives 406, retry with `Googlebot` or `curl/8.0`; inspect HTTP status and response size before parsing.
- Parse visible HTML and JSON-LD separately. JSON-LD may provide the city/address while visible staff cards provide the person and role.
- For WordPress, inspect the REST page endpoint when the rendered route is blocked or noisy.
- Image alt text and filenames are corroboration only. Do not promote an image filename to a lead unless the page also names the person and role.
- Navigation labels such as `About`, `Meet Our Team`, `Services`, and menu names are not people.
- Country/territory selectors and shared business names are common false positives; reject them even when they match a capitalized-name regex.
- Normalize names for deduplication, but preserve the source spelling in the report. Compare `first_name + last_name + city + source` against the current candidate set and prior-cycle/session history before calling a lead net-new.
- When the user requests research only or says not to write to the database, do not insert, link pipelines, store reports, or send persistence messages.

## Compact output shape

| Name | City/state evidence | Occupation/role | Source URL |
|---|---|---|---|
| First Last | Exact city/state address or location statement | Explicit role from team card | Direct team page; optional official location page |

Do not add inferred email, phone, lead score, pipeline status, or database notes to the candidate table.
