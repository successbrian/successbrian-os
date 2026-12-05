# Sep 9, 2026 — Static-Page Verification Notes

## Verified direct-page examples

These examples passed the source-verification gate: the person name, role/business relationship, and Fresno-metro territory were visible in fetched static HTML, not merely in a search snippet.

### Legion Fitness Center — Clovis

- Source: https://legion-fitnesscenter.com/trainers
- Page type: static team/trainer page
- Verified names: Art Esparza; Marlon Sing; Cameron Scharnick; Élon Paige; Randy Hannah
- Evidence pattern: the page lists each name under “The Experts Powering Your Progress” with credentials such as `CFSC-1`, `NASM certified`, `BS degree in Exercise Science`, `ACE and CPR/AED certified`, and `NASM-CPT, PES, CES, VCS`.
- Territory evidence: the same site identifies the business as Legion Fitness Center in Clovis, CA (1570 Tollhouse Rd, Clovis, CA 93611).
- Relevance: local gym trainers/coaches are strong wellness-business prospects.
- Handling note: retain credentials as role evidence, but do not treat a credential suffix as a last name.

### Fresno Event Group — Fresno

- Source: https://www.fresnoeventgroup.com/aboutus
- Page type: static About Us/team page
- Verified people: BarBara Tanimoto; Cindy Bergthold; Nicole Tanimoto
- Evidence: `Barbara began FEG after spending 20 years in the non-profit sector`; `Cindy co-founded FEG with Barbara in 2009`; `Nicole is Barbara's daughter ... began working for FEG in 2010`.
- Territory evidence: `Fresno Event Group, 360 W. Bedford #103, Fresno, CA 93711, USA`.
- Relevance: event planning/coordination business owners and senior team members.
- Handling note: preserve the source’s capitalization quirks only if needed for exact matching; normalize names for deduplication.

## Source-verification rule

A search result is a URL-discovery hint, not a candidate. Before reporting, fetch the direct page and require:

1. visible real-person name;
2. role or business relationship on the same page or a linked static profile;
3. city/address evidence for Fresno, Clovis, Madera, Visalia, Tulare, or Hanford;
4. a short verbatim evidence quote and exact URL;
5. exact normalized name + city/state novelty check before calling the person new.

Do not promote a page that only exposes a business name, generic `info@`/`contact@` address, navigation text, image filename, or search-engine description.

## Search-loop guardrail

Use a small, deliberate search batch (normally 2–3 targeted queries), then fetch direct business/team URLs. If searches repeatedly return generic/tourism pages, produce no actionable direct URLs, or trigger a tool-call guardrail, stop repeating near-identical searches and pivot to direct static-page fetching or a different source class. Record the pivot; do not spend the remaining search budget on retries.
