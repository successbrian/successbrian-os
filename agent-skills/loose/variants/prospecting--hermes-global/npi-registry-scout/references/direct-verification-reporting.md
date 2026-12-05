# Direct Verification and Reporting

Use this reference for a read-only pass that turns NPI discovery results into a compact, insertion-ready candidate list.

## Verification gates

Accept a candidate only when all gates pass:

- NPI lookup by exact `number` returns exactly one record.
- `basic.status` is `A`.
- Normalized `basic.first_name` and `basic.last_name` match the discovered identity.
- A primary taxonomy is present and supplies the occupation.
- The selected address has `address_purpose == "LOCATION"`.
- LOCATION city is an exact target-city match and state is `CA`.
- LOCATION address is a street address, not a PO box.
- LOCATION `telephone_number` is visible and formatted as a public practice phone.
- Canonical profile URL is `https://npiregistry.cms.hhs.gov/result.htm?NPI=<NPI>` and preferably returns HTTP 200.

The NPI API city query is not sufficient geographic proof: verify the LOCATION address itself. Search-result snippets are discovery evidence only; do not use a directory/navigation page as the final source URL when the canonical NPI profile is available.

## Novelty gate

Before reporting, compare normalized `(first_name, last_name, city, state)` against existing records using the exact insertion source tag, e.g.:

```sql
SELECT lower(first_name), lower(last_name), lower(city), lower(state)
FROM people.people
WHERE source = 'chicago_search';
```

Do not treat a unique NPI as proof of novelty. Do not insert or write candidate data during a review-only request.

## Output schema

Return one JSON object per accepted provider:

```json
{
  "first_name": "Example",
  "last_name": "Provider",
  "occupation": "Primary taxonomy description",
  "city": "Target City",
  "source": "chicago_search",
  "source_url": "https://npiregistry.cms.hhs.gov/result.htm?NPI=1234567890",
  "evidence_snippet": "NPI 1234567890; LOCATION street, Target City, CA ZIP; phone 555-555-5555; taxonomy Primary taxonomy; status A",
  "public_phone_if_visible": "555-555-5555",
  "public_email_if_literal": null
}
```

Use `null` for email unless a literal email appears in the verified public source. Never infer an email from a name, domain, phone number, or NPI record.

## Session-derived reporting rule

For a user request that says “return only high-confidence candidates,” omit uncertain candidates, generic directory results, organization-only records, non-target cities, and fields that were not directly observed. Keep the final response compact and lead with the verified candidate objects; put process notes after the objects only when needed.
