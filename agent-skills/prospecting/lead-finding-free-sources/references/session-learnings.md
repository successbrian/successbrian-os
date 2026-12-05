# Session Learnings — Lead Finding (June 9, 2026)

## Best Performing Sources
From live scraping of 2,000+ URLs across the Edina/West Metro area:

### Church Staff Directories (⭐ BEST)
URLs found this session:
- `https://www.cpcedina.org/leaders-and-team` — Christ Presbyterian Church Edina — 46 staff with names, roles, emails
- `https://www.stpatrick-edina.org/staff` — Church of St. Patrick Edina — 10 staff
Pattern: simple static HTML pages with clean `<div>` or `<section>` per person. Role in text, email in `mailto:` links or text. Often at paths like `/leaders-and-team`, `/staff`, `/our-team`, `/about/our-staff`.

### Law Firm Attorney Pages (⭐ NEW FIND)
URLs found this session:
- `https://www.fmjlaw.com/attorneys/` — Fafinski Mark & Johnson — 3 attorneys with emails
- `https://www.bassford.com/attorneys/` — Bassford Remele — 3 attorneys with emails
Pattern: attorney bio pages, each attorney has a personal email (firstname.lastname@firm.com).

### What Did NOT Work
- **Meetup.com**: JS-rendered Next.js app, no contact info in HTML
- **Craigslist**: CL proxy phones (79x-xxx-xxxx), no real individual emails
- **Chamber directories**: All JS-rendered or bot-protected
- **HealthProfs.com**: Nuxt.js app, no content in HTML
- **Realtor.com, Zillow**: Bot protection (429/403)
- **MN state license boards**: Perfdrive/shieldsquare bot protection
- **Google search**: JS-rendered results, emails not in HTML

## Max 3 Per Organization
Hard rule established this session. Never take more than 3 people from one org.
When you find a good directory with 46 people, pick 3 best and note the rest for later.

## City Radius
Prospecting radius: 100 miles from People's Organic, Southdale Center, Edina, MN 55435.
Event location: Southdale Mall, Edina, MN (next to Kowalski's).
