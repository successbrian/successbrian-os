# Session 2026-08-26 — Newsletter/Marketing-Automation + fresh Hugo themes

## Result
41 net-new prospects inserted (DB IDs 269252572–269252614), source='blog-scout', tags=['blogger'].

## Repos harvested (all shallow --depth=100)

| Repo | Category | Unique authors | Net-new |
|------|----------|---------------|---------|
| mautic/mautic | marketing automation (PHP) | 331 | ~40 (BEST find) |
| knadh/listmonk | newsletter (Go) | 35 | ~10 |
| rhazdon/hugo-theme-hello-friend-ng | Hugo theme | 109 | ~18 |
| nodejh/hugo-theme-mini | Hugo theme | 48 | ~20 |
| postalhq/postal | email delivery (Ruby) | 9 | ~3 |
| 1bl4z3r/hermit-V2 | Hugo theme | 11 | ~3 |
| MbinOrg/mbin | federated reddit (PHP) | 8 | 1 |
| bjacquemet/personal-web | Hugo theme | 7 | ~5 |

## Key discoveries

1. **NEW HIGH-YIELD CATEGORY: newsletter / marketing-automation repos.** Mautic (331 authors) yielded ~40 net-new with very low overlap against prior SSG/CMS/theme harvests. listmonk (newsletter) also rich. These are audience-building/monetization-adjacent, squarely in the blog-scout mission. Expand into: mailtrain, phplist, postal (done), listmonk (done), mautic (done), mailcow, sendy (auth-gated per prior note).

2. **pleroma/pleroma FAILED ls-remote** (auth error = repo not on GitHub under that org). Pleroma moved to self-hosted git (git.pleroma.social). Skip; do not retry on GitHub.

3. **id DEFAULT sequence is now correctly `nextval('people.people_id_seq')`.** Plain `INSERT INTO people.people (...) VALUES (...)` auto-assigns id. `INSERT ... RETURNING id` works cleanly with `psql -t -A`. The old "sequence has no default" pitfall is RESOLVED (verified Aug 26).

4. **Concurrent scout agents consume the shared sequence.** Gaps in consecutive id ranges (e.g. 269252584-85 owned by people_discovery_swarm) are NOT failures — they're other cron agents inserting in the same window. Don't treat id gaps as missing rows.

5. **Mautic company-email-heavy:** @acquia.com, @comarch.pl, @dropsolid.com, @mautic.com, @mautic.org, @leuchtfeuer.com, @webmecanik.com dominated raw extraction. After company-domain filter, ~150 personal-emails remained, ~40 net-new. Add these domains to the company drop list.

## Filter notes (this session)
- Emails table has UNIQUE(person_id, email) — NOT unique on email alone. Global email dedup must be done manually with a `WHERE email IN (...)` pre-check before insert.
- 123 of 167 personal-email candidates already existed in DB (74% dupe rate — expected at 4.5K prior blog-scout rows + 269M total people).
- Name artifacts caught: "P. R. d. O" (initials pseudonym) skipped; "Garrett W." (single-letter surname) skipped; "Josh Leeb-du Toit" split incorrectly to "Toit" then manually fixed to "Leeb-du Toit"; "Nils Sandmann" git@softcat.org (company domain) skipped.
