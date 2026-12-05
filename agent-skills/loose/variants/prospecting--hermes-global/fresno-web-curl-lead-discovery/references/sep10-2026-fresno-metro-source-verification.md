# Fresno-Metro Plain-HTML Source Verification (Sep 2026)

## Scope and evidence standard

This is a read-only source-discovery reference. Do not insert, link, or modify any database while using it.

A source is reportable only when the fetched page provides all of the following:

1. A real first and last name, or a clearly named individual profile.
2. An explicit role/occupation or organization role.
3. Exact city evidence for Fresno, Clovis, Madera, Visalia, Tulare, or Hanford (or an explicitly accepted metro boundary).
4. A direct source URL and an HTTP response that is useful for curl-based extraction.
5. Plain/static HTML evidence: visible text, headings, or `application/ld+json`; HTTP 200 alone is not proof of static HTML or lead quality.

Use a browser-like User-Agent, `--compressed`, a bounded timeout, and record the effective URL and byte count. Preserve the direct page URL as the primary source; a separate official location page may corroborate city evidence.

## High-value sources verified in this cycle

| Source | Direct URL | Curl result | Extraction fields | Notes |
|---|---|---:|---|---|
| Blue Moon Yoga | https://bluemoonyogastudios.com/meet-the-team/ | 200, 81,436 B | person name, instructor role, credentials, city | Team names are in visible headings; use the contact/location page for exact city evidence. Contact page also returned 200 (42,269 B). |
| Four Corners Yoga | https://fourcornersyoga.com/team/ | 200, 30,755 B | person name, instructor role, credentials, city | Team names are in visible headings. The attempted contact URL redirected to the homepage, so verify city on the team/about page or a separate location page. |
| Rooted Heart Yoga | https://www.rootedheart.yoga/team-1/ | 200, 39,988 B | person name, instructor role, credentials, city | Text/heading extraction is preferable to image filenames. Pair with an official location/about page before accepting a city. |
| Anew Dawn Massage Therapy | https://anewdawn.massagetherapy.com/about-the-practitioner/ | 200, 7,449 B | practitioner name, role, city/address, phone | Small static page; the practitioner name is embedded in paragraph text rather than only in a heading. |
| Legion Fitness | https://legion-fitnesscenter.com/trainers | 200, 28,262 B | trainer name, role, credentials, city | Trainer page is useful. The guessed `/contact` route returned 404, so use the trainers page plus an official location/address page for city evidence. |
| Fresno Event Group | https://www.fresnoeventgroup.com/aboutus | 200, 21,602 B | person name, business role, organization, city | Local-business/networking source; retain the visible role and the Fresno address as separate fields. |
| Hanford Onyx Counseling | https://www.hanfordonyxcounseling.com/meet-our-team/ | 200, 44,254 B with Googlebot UA | counselor name, role, city | The Hanford office page `https://www.hanfordonyxcounseling.com/connect/hanford-office/` returned 200 (54,206 B) and supplies exact city/address evidence. |
| Mental Therapy / Janelle Manning | https://mentaltherapy.io/psychologist/janelle-a-manning-psyd-fresno/ | 200, 6,634 B | psychologist name, credential, specialty, city/address, phone | Strong individual-profile source with explicit Fresno evidence. Do not infer email if absent. |
| Fresno Metro Ministry staff | https://www.fresnometmin.org/our_staff | 200, 23,137 B | person name, staff role, work email, city | The newer domain is usable; the older `fresnometroministry.org` domain failed in this cycle. Use only literal public emails. |
| Fresno Metro Ministry board | https://www.fresnometmin.org/board | 200, 22,737 B | person name, board role, employer/affiliation, city | Useful for local leadership/networking. Board affiliation is not automatically a personal email or phone. |
| XING / Peggy Armer | https://www.xing.com/profile/Peggy_Armer | 200, 43,176 B | person name, Arbonne role, Fresno location, profile URL | Plain HTML plus JSON-LD Person data. Treat as an MLM/direct-sales lead source and verify recency before outreach; do not infer contact details. |
| Fay Nutrition | https://www.faynutrition.com/find-nutritionists/california-fresno and https://www.faynutrition.com/find-nutritionists/california-visalia | 200, about 71 KB each | dietitian name, credential, specialty, availability, location | Directory pages are useful discovery surfaces. Verify the individual profile and exact city before counting a lead; the Moran Hermesh profile returned 200 (40,833 B), but directory membership alone is not city proof. |
| Theravive Visalia | https://www.theravive.com/cities/ca/visalia.aspx | 200, 11,345 B | counselor name, credential, city | Useful static city directory; require a named profile and explicit Visalia evidence. |

## Lower-confidence or excluded patterns

- BNI Fresno chapter pages returned HTTP 200, but the fetched HTML did not expose a useful member list; do not count the page as a person source without named member cards/profiles.
- Fresno Rotary leadership/membership pages returned HTTP 200, but the fetched HTML was not a reliable person-level extraction surface in this cycle.
- LinkedIn profile URLs returned HTTP 999 with curl; use only as snippet-level discovery, not as a curl-accessible plain-HTML source.
- Healthgrades URL guesses can return 404. Verify the exact profile URL before reporting it.
- Oasis Eating Recovery returned a very large page and redirected the team/staff route to the homepage. Treat as noisy/dynamic until a stable individual page is found.
- Search snippets, image filenames, alt text, and generic directory listings are discovery aids only; they are not sufficient identity/city proof.

## Recommended extraction schema

For each accepted person record, retain:

- `first_name`, `last_name`
- `occupation` / `role`
- `city`, `state`
- `source_url`
- `evidence_snippet`
- `source_type` (team, practitioner profile, staff, board, directory, MLM profile)
- `phone`, `email` only when literally present on the source
- `http_status`, `effective_url`, `response_bytes`
- `static_html_evidence` and caveats

Do not infer a phone, email, city, current employer, or recency from a nearby practice, search snippet, image name, or unrelated page.

## Curl probe pattern

```bash
curl -sL --compressed --max-time 25 \
  -A 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36' \
  -o /tmp/source.html \
  -w '%{http_code} %{size_download} %{url_effective}\n' \
  'https://example.org/team/'
```

A 200 response is only an accessibility signal. Inspect visible text, headings, JSON-LD, redirects, and exact city evidence before classifying the page as a usable lead source.
