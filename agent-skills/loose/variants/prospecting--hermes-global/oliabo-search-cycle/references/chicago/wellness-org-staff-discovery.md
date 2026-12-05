# Wellness Organization Staff Page Discovery

> Discovered Cycle 85 (Jul 11, 2026) — wellnesshouse.org/team yielded 3 real staff emails.

## Why Wellness Orgs Work

Wellness organizations, cancer support centers, community health non-profits, and holistic health organizations often use the same Squarespace or WordPress templates as churches. Their staff pages contain real person names, roles, and email addresses in plain HTML or lightly-obfuscated JS.

They are the next viable source class after church staff directories are exhausted.

## Search Patterns

```
site:*.org/team [city] wellness
site:*.org/about/staff [city] health
site:*.org/team [city] cancer support
site:*.org/about/leadership [city] wellness
```

## Confirmed Working Example: Wellness House (Hinsdale, IL)

**URL:** `https://wellnesshouse.org/team`
**Organization:** Cancer support/wellness non-profit, ~client-facing staff with real emails
**Yield:** 3 staff emails + 2 phone numbers

| Name | Email | Phone |
|------|-------|-------|
| Kelli Mitchell | kmitchell@wellnesshouse.org | 630-654-5197 |
| Thelma Razo, LSW | trazo@wellnesshouse.org | — |
| Christine Jo'nel Adley | cjonel@uic.edu | 312-355-3063 |

**Extraction technique:** Emails embedded in React JSON/JS hydration chunks (not simple `<a href="mailto:">` tags). Use grep on raw HTML:
```bash
grep -oaP '[\w.+-]+@[\w-]+\.[\w.-]+' /tmp/page.html | sort -u | grep -v 'info@\|@example\|noreply\|no-reply\|\.png\|\.jpg'
```

## What to Look For

- `/team`, `/about/staff`, `/about/leadership`, `/our-team` paths
- Cancer support orgs, community health centers, free clinics, wellness non-profits
- Organizations with `@orgname.org` or `@orgname.com` email domains (not gmail)
- Avoid: hospital systems (large, often JS-rendered), for-profit wellness chains (generic contact forms)

## Expected Yield

- 3-10 staff emails per organization with plain HTML
- Most are Chicago metro leads even if based in suburbs — tag as `city='chicago'`
- Quality score: 65-70 (work emails at wellness orgs)

## Pitfalls

- Many wellness org sites are JS-rendered (Next.js, Squarespace image blocks) — curl returns empty shell
- Staff turnover means some emails may bounce — verify after insertion
- Max 3 per organization (shared-table rule across all sources)
