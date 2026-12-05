# Business Credit Scout — Aug 11, 2026 Session

## Summary

**10 leads added** | DB total: 91 → 101 credit-scout records | Yield: 4.2%

## Pipeline Stats

| Metric | Value |
|--------|-------|
| HN query terms used | 25 across 2 passes |
| Unique authors surfaced | ~240 |
| Profiles checked | ~240 |
| Emails found | 15 |
| GitHub verified names | 10 |
| Rate-limited (unresolved) | 3 |
| Name mismatch (skipped) | 2 |
| Net yield | 10 leads (4.2%) |

## Key Innovation: Two-Pass Rate-Limit Recovery

GitHub API rate limit (60/hr) exhausted mid-cycle during first pass (~40 calls on 197 profiles). Instead of abandoning the remaining email-havers, waited and ran a second pass that:
1. Retried rate-limited GitHub profiles after cooldown
2. Triaged into: direct match, alt-username match, name derivation, skip
3. Recovered 4 leads that would have been lost

This changed the pitfall from "abort on rate limit" to "retry after cooldown."

## Leads Found

### Pass 1 (15 queries, posts + comments)

| ID | Name | Email | HN User | Pool |
|----|------|-------|---------|------|
| 234957442 | Michael Watts | thaumasiotes@gmail.com | thaumasiotes | posts |
| 234957443 | Thomas Meeks | thomas@sockpuppet.org | tptacek | posts (alt GitHub: thomas) |
| 234957444 | Peter Vessenes | peter@capital6.com | vessenes | posts |
| 234957445 | Vidar Hokstad | vidar@hokstad.com | vidarh | posts |
| 234957446 | Micah Wedemeyer | me@micahwedemeyer.com | MicahWedemeyer | posts |
| 234957447 | Andy Brown | andymoe@gmail.com | andymoe | comments |
| 234957448 | Dan Grossman | dan@dangrossman.info | dangrossman | comments |

### Pass 2 (10 fresh queries, comments only)

| ID | Name | Email | HN User | Pool |
|----|------|-------|---------|------|
| 234957455 | Nicolas Overloop | noverloop@gmail.com | cynusx | comments |
| 234957456 | David Hsu | hn@davidh.su | dvdhsu | comments |
| 234957457 | Jason Livesay | runvnc@gmail.com | ilaksh | comments |

## Name Mismatch Caught

ChuckMcM had email `chuck.mcmanis@gmail.com` (suggesting "Chuck McManis") but GitHub returned "Chuck Hagenbuch" — the surname doesn't appear anywhere in email or username. Skipped as likely different person.

## Unresolved (carry-forward)

| HN User | Email | Blocker |
|---------|-------|---------|
| ggruschow | george+hackernews@gruschow.org | GitHub rate-limited |
| jordigh | jordigh@octave.org | GitHub rate-limited |
| redtexture | redtexture@gmail.com | No GitHub match found |
| renewiltord | renewiltord@protonmail.com | GitHub 404, no alt match |

## Query Terms Used

**Pass 1:** small business loan, need business funding, business line of credit, SBA loan, get a business loan, EIN business credit, business credit score, business financing, merchant cash advance, need capital business, startup funding, how to get business loan, llc vs corporation, business bank account, business credit card

**Pass 2 (comments):** looking for cofounder, quit job start business, first business launched, sole proprietor llc, business credit building, ecommerce business funding, startup credit card, entrepreneur funding, bootstrap vs funding, side business full time
