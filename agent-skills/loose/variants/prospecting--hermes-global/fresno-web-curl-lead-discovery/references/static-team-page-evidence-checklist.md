# Static Team-Page Evidence Checklist

Use this checklist for research-only discovery from direct wellness, fitness, counseling, nutrition, and business team pages.

## Acceptance gate

A candidate is reportable only when all five checks pass:

1. **Direct page accessibility** — Fetch the direct page with a browser-like User-Agent and `--compressed`; record HTTP status, effective URL, and response size. HTTP 200 is only an accessibility signal.
2. **Identity** — The full person name appears in visible page text or a `Person` JSON-LD block. Do not accept a name found only in an image filename, `src`, `alt`, `data-bg`, URL slug, navigation, footer, or country/territory dropdown.
3. **Role** — An explicit role/occupation appears in the same person card, profile, or immediately adjacent visible text. A credential alone is supporting evidence, not a substitute for a role.
4. **Exact city** — The target city appears in a visible address/location block or is corroborated by an official location page. Do not infer city from a county, service area, nearby office, or a directory URL whose listings show another city.
5. **Novelty** — For a “novel” request, run a read-only exact normalized `first_name + last_name + city + state` check. If the check times out or is unavailable, label novelty **unresolved**; never call the candidate new by assumption.

## Evidence record

Return only:

- Full name
- Explicit role
- Exact city/state
- Direct source URL
- Short verbatim name/role/city snippet
- HTTP status, effective URL, and response size
- Literal public email/phone only when present on the source
- Caveat if city or novelty evidence is incomplete

Do not infer contact details from a business email pattern, shared address, image name, or nearby practice.

## High-value false-positive filters

Reject:

- Country/territory selector entries such as `Sierra Leone`, `San Marino`, or `New Zealand`
- Navigation/menu/footer links and repeated organization names
- Business names, brand names, and names ending in `LLC`, `Inc`, `Studio`, `Center`, `Clinic`, `Fitness`, `Wellness`, or similar
- Credential-only strings and credentials parsed as surnames (`MD`, `LMFT`, `NASM-CPT`, `ACE-CPT`, `PhD`, etc.)
- Image-filename/alt-text names such as `Bri Headshot.jpg` or `Cami Headshot.jpg`
- First-name-only cards where the surname exists only in a filename
- Directory listings whose visible records do not match the requested city

## Session-derived examples

- **Amenities Salon & Spa** — Visible cards exposed first names and roles, while surnames appeared only in image filenames. Reject the inferred full names.
- **Clovis Laser Skin Care** — The fetched page exposed no named team members. Do not manufacture candidates from page metadata.
- **Fay Nutrition city pages** — The fetched pages contained directory chrome but no usable person records. Do not infer names from URLs or search snippets.
- **Theravive Visalia URL** — The fetched page displayed listings for other cities. A city-matching URL is not city evidence; reject unless the visible listing/profile itself says Visalia.
- **Legion Fitness, Fresno Event Group, Hanford Onyx, Mental Therapy, and Fresno Metro Ministry** — These are useful patterns only when the name, role, and exact city are all preserved from visible text or structured data.

## Bounded workflow

1. Fetch a small set of promising direct pages.
2. Parse visible text and JSON-LD; inspect each candidate in context.
3. Corroborate exact city on the same page or an official location page.
4. Run read-only novelty checks for the short list.
5. Stop after the bounded batch and return the evidence-backed partial list. Do not keep spending tool calls on retries once the acceptance gate has been applied.

No database inserts, updates, pipeline links, or report writes are part of this workflow.
