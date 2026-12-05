# Fresno-Metro Static Team-Page Verification — Sep 2026 Session Notes

## Scope
Read-only research for real people on direct static team, staff, practitioner, or profile pages in Fresno, Clovis, Madera, Visalia, Tulare, and Hanford. Do not write to a database.

## Evidence hierarchy
1. **Person-specific exact city:** individual profile address or card explicitly says `Fresno Office`, `Clovis Office`, etc.
2. **Same-page organization address:** team page names the person/role and the same page contains a street address in a target city. Label this as organization-level evidence when the individual office is not stated.
3. **Structured data only:** JSON-LD `Person`, `MedicalOrganization`, or `Place` can corroborate a role/address, but report it as structured evidence and do not silently present it as a visible team card.
4. **Reject:** search snippets without a direct page, first-name-only coaches, business-only names, county/region-only locations, or people whose bio places them outside the target metro.

## Reusable extraction pattern
- Fetch with a browser-like User-Agent and `--compressed`; retry a crawler agent only when the first response is sparse or returns 406.
- Strip scripts/styles for visible text, but separately parse `application/ld+json`.
- If a requested team URL redirects to the homepage, inspect the HTML for embedded staff cards, headings, and JSON-LD before discarding it.
- Extract only literal emails/phones. Label `info@`, `support@`, practice phones, and office phones as business/shared; never infer a personal contact from a name/domain.
- Cap output at three people per organization unless the user asks for more.

## Validated source shapes from this session
- **Zimmerman Therapy Group:** `/team` cards pair each full name with an explicit `Clovis Office` or `Fresno Office`; footer supplies shared phone/email. Strongest pattern for person-specific city evidence.
- **Fresno Family Therapy:** `/fresnocounselor/` lists full names and LMFT/LCSW/APCC roles; page footer lists Fresno and Clovis office addresses. Use the team page plus footer, not a search snippet.
- **Wellspring IFC:** `/our-team` contains accordion staff bios and a Fresno office footer. Include the founder when the person-to-city link is clear; treat other staff as organization-level unless an individual office is shown.
- **Oasis Eating Recovery:** `/meet-our-team/` may redirect to `/` while retaining embedded cards (`Alicia Alva`, `Dr. Tatum`). Use full names only; use `/contributors/louisa-gee-lmft/` for a direct profile. Shared phone/email are business contacts.
- **Blue Moon Yoga:** names and roles are in plain headings; shared `hello@bluemoonyogafresno.com` is visible. Use explicit studio-manager wording for Clovis evidence.
- **Old Town Yoga:** `/team` exposes name + role pairs; site identity states Clovis. No personal contact values were visible.
- **Rooted Heart Yoga:** team bios plus JSON-LD organization address `8959 North Chestnut Avenue, Fresno, CA 93720`; personal-looking emails are visible for some staff. Treat the address as organization-level unless the bio names Fresno/Clovis directly.
- **A New Dawn Massage:** practitioner name and role appear in visible text; Fresno ZIP and phone are visible in the footer.
- **Tempo the Studio Lagree:** homepage/profile data names Christie Long as owner/lead instructor and identifies Visalia; shared email is visible.
- **Mental Therapy:** direct psychologist profile gives full name, role, Fresno practice address, and phone.
- **Clovis Counseling:** `/about-us.php` names Dr. Valente Orozco and gives Clovis address/phone.
- **Legion Fitness Center:** founder appears in JSON-LD with a Clovis structured address and phone, but no normal team card; mark as structured/provisional rather than fully visible.
- **Fresno Gymnastics:** many coaches are first-name-only; exclude under the full-name gate even when role and Fresno organization context are clear.
- **Fay Nutrition:** city landing pages are dynamic/directory-style and did not expose person-level names/roles in static extraction; do not report as verified candidates without a direct profile.

## Reporting contract
Return a compact table with `name`, `role`, `city`, `source_url`, and literal visible `email/phone` only. Add a short evidence note when city or contact scope is organization-level. Keep verified rows separate from provisional/excluded candidates and state explicitly that no database writes occurred.
