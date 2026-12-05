# Fresno static discovery lessons (Sep 2026)

## What worked

- Fetch known business-owned pages directly with a browser User-Agent. For `curl`, use `--compressed`; for `urllib`, request `Accept-Encoding: identity` or explicitly decompress gzip. A successful HTTP status is not identity evidence.
- Static team/staff pages were the best source shape: Blue Moon Yoga, Four Corners Yoga, Rooted Heart Yoga, Old Town Yoga, Legion Fitness, Hanford Onyx Counseling, and Integral Psychiatry & Counseling exposed named people with roles in HTML.
- Rula city pages expose JSON-LD `Person` entries; individual provider pages expose the exact city and role in the title/text. Treat Rula's generic help-line number as organization-level contact, not personal contact.
- Wellness.com exposes JSON-LD `LocalBusiness` entries, but mixes businesses and practitioners. Keep the directory listing only as discovery until a person-specific profile page supplies the full name, role, and city.
- For research-only requests, return an evidence table and stop: no database inserts, pipeline links, report storage, or outbound messages.

## Durable fallback pattern

1. Set a hard `web_search` budget before starting (normally 8–12 calls total; fewer for one source class).
2. Batch genuinely independent city/profession queries in parallel; do not fan out near-duplicate variants.
3. If `loop_web_search_cap` appears, stop searching immediately and continue with already collected URLs, `browser_navigate`/`browser_snapshot`, or direct `curl`/`urllib`.
4. If `web_extract` reports that its configured backend is search-only (for example, ddgs), do not retry the same extraction call. Switch to browser extraction or direct static-page access.
5. After two or three consecutive timeouts, auth/JS blocks, or non-local results, pivot rather than repeatedly retrying the same source.

## Evidence gates

A reportable candidate needs all four: full name, explicit role/occupation, exact target city/state, and a direct person/profile or practitioner page. Preserve literal phone/email values only when shown; use `null` when absent. A practice phone or shared organization email is not a personal contact. Normalize and deduplicate on `name + exact city + source`, and cap results at three people per organization.
