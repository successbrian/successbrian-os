# Sep 9, 2026 — Alternative Directory and Static-Page Verification

Use this reference when NPI and Wellness.com are exhausted and the task is research-only (no insertion or outreach).

## Rula city pages: structured JSON-LD

Rula city pages such as `https://www.rula.com/therapists/ca/fresno` serve large static HTML pages containing embedded `application/ld+json` blocks. Each city page can expose roughly 50 `@type: Person` entries.

Extract, at minimum:

- `name`
- `jobTitle`
- `honorificSuffix`
- `url` / `@id`
- `workLocation.address.addressRegion` (usually `CA`)
- the city page URL/title as territory evidence

Keep the Rula profile URL as the source URL. Do not treat the numeric identifier in the slug as evidence from the NPI API; the evidence is the public Rula page itself.

Candidate names with compound surnames (for example, `Johal-Dhillon`, `Aguilera de Gomez`, or `Ensom-Lewis`) must retain the complete surname for matching. Do not split on every space and accidentally turn a middle name or compound surname into a different person.

## TherapyDen: direct-page gate

TherapyDen profile URLs can return either an individual profile or a generic directory page. Accept a candidate only when the fetched page has all of:

1. an individual name in the title/heading;
2. a credential or professional role;
3. a visible target-city location;
4. the exact profile URL.

Reject generic titles such as `Find Local Therapists` or `Find Local Therapists, Psychologists and Counselors`, even if the requested URL contains a person's name. A URL alone is not evidence that the page resolved to that person.

## Static team pages

For direct clinic, counseling, or fitness team pages, require a named person plus a role/bio on the page and a same-page or linked static address identifying the target city. On the verified Legion Fitness Center example, trainer names appeared in `h3` headings and the page identified Clovis, CA; headings alone are not sufficient without the location/business evidence.

## Novelty-check parser guard

A common PostgreSQL command pattern is:

```sql
SET enable_seqscan=off;
SELECT first_name,last_name,city,state,source
FROM people.people
WHERE state='CA'
  AND lower(first_name)=lower(:first)
  AND lower(last_name)=lower(:last)
  AND lower(coalesce(city,'')) IN (:target_cities);
```

When `psql -c` runs both statements, its output may contain a literal `SET` line before the data rows. Never count `SET` as a database match. Parse only rows matching the expected column shape, or run `SET` and `SELECT` as separate commands. A candidate is new only when the parsed result set is empty.

For compound surnames, compare the complete normalized surname. For research-only work, stop after novelty verification; do not insert, link, or send anything.

## Reporting gate

Report only candidates that pass all three gates:

- **Identity:** named real person, not a business or generic directory heading.
- **Role:** explicit healthcare/wellness occupation or credential.
- **Territory:** exact Fresno, Clovis, Madera, Visalia, Tulare, or Hanford evidence.
- **Novelty:** empty exact normalized name + city/state result in the people database.

Keep a short verbatim evidence snippet and the direct URL for every reported person. Use `null` for phone/email when the public page does not expose them.
