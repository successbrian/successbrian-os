# Fresno-Area Healthcare Profile Verification Notes

## Purpose
Session-specific reference for public-web discovery of named individual wellness and healthcare practitioners in Fresno, Clovis, Madera, Visalia, Tulare, and Hanford, CA. Use as a verification pattern, not as a permanent prospect list.

## Direct-page pattern that worked
- `browser_navigate` successfully loaded individual Healthgrades, Psychology Today, and MentalTherapy profiles even when `web_extract` could not fetch them.
- After navigation, inspect the page title, breadcrumb, practitioner heading, specialty heading, practice address, and visible phone link.
- A Healthgrades “Show Phone Number” button is not itself a public phone value. Include a phone only after the number is visible in the page snapshot or a public search snippet.
- Psychology Today may expose the phone as a visible link and may expose an email action without revealing the address. Record `email: null` unless the literal address is public.

## Verified examples from the session
- Janelle A. Manning — MentalTherapy profile: Fresno psychologist, PSYD; license `PSY27507`; phone `559-449-2730`; practice at 1141 W Shaw Ave, Suite 203, Fresno.
- Debra L. Winegarden--MindDivers — Psychology Today: Clovis psychologist, PhD; phone `(559) 529-6886`; profile identifies Clovis and an AASECT-certified sex-therapy credential.
- Diane Warne — Healthgrades: Clovis counselor; phone `(559) 326-5696`; practice at 619 Woodworth Ave Ste 201, Clovis.
- Carol Atkinson — Healthgrades: Madera counselor, PhD; phone `(559) 696-1270`; practice at 26045 Avenue 17, Madera.
- Alexandro Vargas — Healthgrades: Visalia psychologist, MBA; phone `(559) 635-4252`; practice at 1810 S Central St, Visalia.
- Dr. Emily Lara — Healthgrades: Visalia psychologist, PsyD; phone `(559) 429-8217`; practice at 204 N Floral St Ste D, Visalia.
- Corine Hart — Healthgrades: Hanford counselor, M; phone `(559) 582-4481`; practice at 1393 Bailey St, Hanford.

## Search-result-only candidates
Search snippets can identify useful candidates, but they are weaker than direct pages. Examples included individual Healthgrades profiles for Melissa Garcia (Madera counselor), Mariam Agayan, Robert Nuzzolese (Madera), Emily Lara, and Samantha Crowley (Tulare). Re-open each live profile before final delivery.

## Tool-budget and backend fallback
- Respect the web-search call cap. After a cap or repeated non-progress, stop retrying and switch to direct page access.
- If `web_extract` reports that the configured backend is search-only or unavailable, do not retry the same call. Use `browser_navigate` plus `browser_snapshot` for profile verification.
- `browser_click` refs are page-local and may be stale after navigation; if a click fails, re-snapshot before retrying.

## Provider quirks
- Healthgrades profiles often show the practitioner, specialty, city, address, and a “Show Phone Number” control. Only record the phone after it is actually revealed or present in a public snippet.
- Psychology Today may show a phone link and an “Email” action without exposing the email address. Do not infer the address.
- MentalTherapy can expose license, NPI, address, and phone in the page body, making it useful for evidence-rich verification.

## Reporting rules
- Include only named individuals; never include an unnamed clinic or business.
- Use exact target-city evidence; do not substitute a nearby city or county.
- Keep the final payload compact and JSON-like: `first_name`, `last_name`, `occupation`, `city`, `source_url`, `evidence`, `phone`, `email`.
- Do not insert into a database unless the user explicitly requests persistence.
