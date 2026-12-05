# YouTube Browser Fallback for Forex Prospecting

Use this only after the normal GitHub/Show HN and podcast-RSS passes are exhausted or return no net-new prospects.

## Why it works
YouTube search can expose current forex educators and channels even when Reddit, X, and static YouTube scraping are blocked. The browser-rendered DOM also exposes channel names, linked websites, and sometimes public contact links.

## Procedure
1. Open YouTube search for a focused query such as `forex trading strategy`, `forex scalping`, `currency pairs`, or `forex education`.
2. Collect channel names from result cards, not just video titles.
3. Open each channel page and expand the description/about dialog.
4. Follow the channel's official website link. Prefer the website's contact/about/team page over guessing an email pattern.
5. Inspect rendered links with browser console when needed:
   - `[...document.querySelectorAll('a')].map(a=>({text:a.innerText,href:a.href}))`
   - Filter for `mailto`, `contact`, `support`, `info`, `email`, or `@`.
6. Capture the public email and the exact source URL.
7. Classify the contact:
   - Personal: named owner/instructor email, e.g. `first@domain`.
   - Generic business: `support@`, `info@`, `contact@`, or `partners@` only when the business/channel name is clear.
   - Do not invent a personal name from a role address.
8. Deduplicate by normalized email before insertion.
9. If the exact name/source already exists, reuse its person ID and attach the new email. Do not create another duplicate person row.
10. Read back the joined `people.people` + `people.emails` rows and report only verified inserts/attachments.

## Useful examples from the validated fallback
- Tier One Trading contact page exposed named instructors and direct addresses.
- JeaFx exposed `mailto:james@jeafx.com` through its Email link.
- TradingLab, Top Master Trader, The Trading Floor, and HankoTrade exposed public business contact addresses on official contact pages.

## Pitfalls
- YouTube may hide the email behind sign-in; do not bypass login or guess the address.
- A channel name is not automatically a person's name. Use a brand name only for a clearly branded generic address.
- A website's generic support address is still usable when the business identity is explicit, but label it as generic in reasoning.
- Do not treat a failed static scraper as proof that YouTube has no prospects; try the browser-rendered search path.
