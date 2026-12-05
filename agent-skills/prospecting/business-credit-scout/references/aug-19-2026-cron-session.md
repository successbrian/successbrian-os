# Aug 19, 2026 — Business Credit Scout Cron Session

## Summary

- **7 net leads** from 1,471 profile checks across 3 passes (0.48% net yield)
- 55 fresh queries × 3 tags = 165 HN API calls
- 47 candidates with valid emails (3.2% email yield)
- 6 quality rejects caught by new traps
- 8 candidates lost to no-name extraction

## Pass Breakdown

| Pass | Authors | Emails | Inserts | Rejects | Method Mix |
|------|---------|--------|---------|---------|------------|
| 1 | 365 | 11 | 1 | 2 | domain_extraction |
| 2 | 567 | 19 | 2 | 4 | domain_extraction (2) |
| 3 | 539 | 17 | 4 | 0 | domain_extraction (3), hn_username (1) |

## Leads Inserted

| ID | Name | Email | HN User | Method |
|----|------|-------|---------|--------|
| 235210612 | Matthew Anderson | matthew.anderson@stellisoft.com | Stellisoft | domain_extraction |
| 235210796 | Alex Kritchevsky | alex.kritchevsky@gmail.com | ajkjk | domain_extraction |
| 235210798 | Jeffrey Rogers | jeffreyrogers27@gmail.com | jeffreyrogers | hn_username |
| 235210902 | Senad Dizdar | senad.dizdar@gmail.com | sdizdar | domain_extraction |
| 235210903 | Sean Palmer | sean.palmer@gmail.com | sp332 | domain_extraction |
| 235210904 | Greg Brooks | greg.brooks@better-cities.org | gwbrooks | domain_extraction |
| 235210905 | Matt Wolf | matt@mattwolf.net | ecommercematt | domain_extraction |

## Quality Rejects (Marked status='rejected')

| ID | Name | Email | Reason |
|----|------|-------|--------|
| 235210610 | Tom How | hn@ycombinator.com | hn@ = role-based prefix (YC) |
| 235210797 | Ioc Exchange | peterrenshaw@ioc.exchange | `.exchange` = fediverse instance |
| 235210799 | Tom Myqh | tommyqh@gmail.com | garbage surname from local-part prefix |
| 235210800 | Shining Wizard | vadim@cosquare.co | pseudonym HN username (mrShiningWizard) |
| 235210801 | Georgetown Edu | jb2956@georgetown.edu | `.edu` = university email |

## New Quality Traps Discovered

1. **`hn@` role prefix** — `hn@ycombinator.com` is a YC role alias, not personal
2. **`.exchange` fediverse** — `ioc.exchange` is a Mastodon instance
3. **`.edu` university** — `georgetown.edu` is an educational institution
4. **PSEUDONYM_WORDS** — `mrShiningWizard` produces "Shining Wizard" via CamelCase
5. **Garbage surname from local-part prefix** — `tommyqh` → "Myqh" (only 1 vowel)

## Improvements Deployed

- `name_from_email_v4()` — added Case 4 for provider-domain local-part prefix extraction
- Extended ROLE_PREFIXES: `hn`, `hacker`, `security`, `privacy`, `legal`, `sikkerhetsansvarlig`
- Extended FEDIVERSE_DOMAINS: `ioc.exchange`, `fosstodon.org`, `hachyderm.io`, `mastodon.world`, `mastodon.xyz`, `techhub.social`, `federate.social`, `social.lol`
- Extended TLDS: `edu`, `gov`, `mil`, `exchange`, `social`, `cloud`, `page`, `academy`, `network`, `digital`, `energy`, `global`, `international`, `institute`, `systems`, `solutions`, `ventures`, `community`, `center`, `foundation`, `partners`, `holdings`, `enterprises`, `services`
- Extended BRAND_WORDS: `exchange`, `cloud`, `network`, `international`, `institute`, `foundation`, `holdings`, `enterprises`, `academy`, `center`, `community`, `energy`, `global`, `page`
- Extended COMMON_FIRST: `jeffrey`, `duncan`, `alexander`, `lawrence`, `stephen`, `martin`, `nathaniel`, `sebastian`, `ted`, `ed`, `ken`, `neil`, `craig`, `rob`, `curt`, `guy`, `dean`, `ross`, `andy`, `shaun`
- New PSEUDONYM_WORDS set for detecting fantasy/RPG HN usernames
- New EDUCATION_DOMAINS check for `.edu`/`.ac.uk`/etc.

## Working Script

The v3 script at `/tmp/bc_scout_v3.py` is the canonical implementation as of this session. It includes:
- `valid_personal()` with all quality checks (fediverse, edu, pseudonym, role prefix, garbage words)
- `name_from_email_v4()` with Case 4 local-part extraction
- `hn_username_to_name()` with pseudonym detection
- `plausible_name()` with PSEUDONYM_WORDS and BRAND_WORDS checks
- 3-tag querying (comment, ask_hn, story)
- 2-vowel quality gate on v4 local-part extractions
