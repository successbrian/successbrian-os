# Research-Only Professional/MLM Reporting Reference

## Purpose

Use this reference for read-only candidate research across public professional/license directories, direct wellness/business pages, and MLM/direct-sales profiles. It captures the evidence contract and field mappings validated during the Fresno-metro Sep 2026 research session.

## Candidate schema

Return one object per verified person:

```json
{
  "name": "First Last",
  "role_company": "Role — Company/organization",
  "city": "Exact city, CA",
  "source_url": "Direct page or API URL",
  "evidence_level": "direct-page | government-api | snippet-only",
  "evidence": "Short literal or near-verbatim role/city evidence",
  "phone": "Literal public value or null",
  "email": "Literal public value or null"
}
```

Do not infer a personal contact from a practice address, shared office number, company homepage, or another person's profile. Shared business contacts may be included only when clearly labeled as organization-level contact details.

## Source-specific field mapping

### CMS NPI Registry API

- Endpoint: `https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=<city>&taxonomy_description=<taxonomy>&limit=200&enumeration_type=NPI-1`
- Use `result.number` for the NPI, not `basic.number`.
- Use `result.basic.first_name` and `result.basic.last_name`.
- Use the first address with `address_purpose == "LOCATION"` for exact city, state, street, postal code, and `telephone_number`.
- Build a candidate-specific source URL with `number=<NPI>` when possible; otherwise retain the exact API query URL.
- NPI has no email field. Set `email: null` rather than guessing.
- Exact city evidence comes from the returned LOCATION address, not from the query parameter.

### Direct practitioner/team pages

Fetch the direct page with a full browser User-Agent and `--compressed`; strip scripts/styles for visible text and separately inspect JSON-LD. Require a named person, explicit role, and exact city/address on the person page or a clearly linked official location page.

Validated session examples:

- Janelle A. Manning — psychologist, Fresno; Mental Therapy profile states Fresno, CA, license PSY27507, 1141 W Shaw Ave Suite 203, Fresno, and phone `559-449-2730`.
- Onyx Trauma Healing Center team — Hanford; team page names Kelly Baker, Helmine Friesen de Bigler, Tanya Watson, Jessica Criner, Monique Hall (Wellness Coach), and Keondra Hernandez (Doula). The linked Hanford office page gives `619 N. Irwin Street, Hanford, CA 93230` and organization phone `(559) 772-4677`.
- Dawna Lord — owner, Reiki Master, and certified massage therapist at A New Dawn Massage & Wellness Therapy; direct page states Fresno, CA 93720 and `(559) 260-0505`.
- Christie Long — owner and lead instructor at Tempo the Studio Lagree; direct page states Visalia and lists `tempolagree@gmail.com` and `(818) 281-2572`.
- Fresno Event Group — direct page names Barbara Tanimoto, Cindy Bergthold, and Nicole Tanimoto and gives `360 W. Bedford #103, Fresno, CA 93711`, `559.709.8603`, and `barb@fresnoeventgroup.com`.
- Fresno Metro Ministry staff/board — direct pages give exact Fresno addresses and organization contact `info@fresnometmin.org`, `(559) 485-1416`; staff roles include Erika Lopez, Director of Community Health & Impact, and Aaron De La Cerda, Farm & Garden Program Director. Board page identifies Christina Alejo as President and Director, Holistic Wellness Program.

### MLM/direct-sales profiles

- Prefer individual XING/LinkedIn profile pages over brand/company pages.
- A search snippet can establish a discovery candidate only when it explicitly names the person, direct-sales role, and exact city. If the profile page is blocked or inaccessible, mark `evidence_level: "snippet-only"` and set phone/email to `null`.
- Session discovery examples included Laurel Montoya (Arbonne, Fresno), Victoréa Lynn (Arbonne, Clovis), Jacqueline Begin (Arbonne, Madera), and Mary Durazo (Scentsy, Visalia). These were not treated as direct-page verified when LinkedIn could not be opened.
- XING profile `https://www.xing.com/profile/Peggy_Armer` directly states Peggy Armer, Arbonne International Independent Consultant, Fresno; no public phone/email was shown, so both remain `null`.

## Search-budget and cap lesson

A bounded search plan is part of the workflow, not a late-stage optimization. Batch independent city/profession queries, then immediately fetch and verify the best URLs. After two or three consecutive timeouts, non-local results, or auth/JS blocks, stop that source and pivot to direct URLs or collected evidence. The session hit the tool guardrail `loop_web_search_cap` after 50 web-search calls; the correct response is to stop further near-duplicate searches, preserve already collected evidence, and report the partial verified set rather than retrying the same query family.

## Deduplication and reporting gates

- Normalize case/whitespace and deduplicate on `name + exact city + source` before reporting.
- Keep one canonical source per person unless a second source materially improves role, city, or contact evidence.
- Separate `verified` candidates from `snippet-only` candidates and from rejected generic company pages.
- Never call a candidate fresh without a novelty check against the current candidate set and prior-cycle/session history.
- For research-only requests, perform no database insert, pipeline link, report storage, or message send. State that no writes occurred.
