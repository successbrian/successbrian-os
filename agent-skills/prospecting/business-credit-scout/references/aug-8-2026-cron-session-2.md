# Aug 8, 2026 — Cron Session #2

## Pipeline Summary

| Metric | Value |
|---|---|
| Queries | 60 (20 terms × 3 tags) |
| Authors checked | 517 |
| Emails found | 18 (3.5%) |
| GitHub primary | 0 (0%) |
| GitHub alt | 6 |
| Domain extraction | 3 |
| Net inserted | 7 |
| Rejected (inline) | 9 |
| Rejected (post-audit) | 2 |
| DB total after | 189 |

## Leads Inserted

| Name | Email | Method | HN User | ID |
|---|---|---|---|---|
| Zain Allarakhia | zain@za1.co | github_alt | zallarak | 234987973 |
| Steve Fink | sf@stevefink.net | prefix_match | stevefink | 234987974 |
| Omid Sadeghpour | somid3@gmail.com | github_alt | somid3 | 234987976 |
| Erica Biz ⚠️ | erica@erica.biz | domain_parts | ericabiz | 234987981 |
| Hajo Noerenberg | hn@mjt.me.uk | github_alt | michaelt | 234987984 |
| Nate Hashem | hashem@gmail.com | github_alt | nhashem | 234987985 |
| Euwyn Poon | euwyn@27bc.com | github_alt | newy | 234987986 |

## Post-Insert Rejections

| Name | ID | Reason |
|---|---|---|
| Sam Dtho | 234987977 | Garbage extraction: `samdtho@gmail.com` → "Sam" + "Dtho". "Dtho" not a real surname. |
| CJ Lazell | 234987975 | GitHub `cj` (2-char generic) returned "CJ Lazell" but email `leucine_eerie.07@icloud.com` has zero connection. Random match. |

## Quality Flags

| Name | ID | Flag |
|---|---|---|
| Erica Biz | 234987981 | `quality_warning_tld_surname` — `.biz` is a gTLD, should have been stripped. Domain `erica.biz` is a real personal site though. |

## New Pitfalls Discovered

1. **`.biz` TLD missing from TLDS set** — caused "Erica Biz" extraction. Fixed: added `biz` + 20+ other gTLDs to TLDS set in `name_from_email_v3()`.

2. **Short GitHub username trap (1-3 chars)** — `cj` (2 chars) is too generic to trust for name verification. If len(gh_username) <= 3 AND surname not in email/domain → reject.

3. **GitHub-email disconnection trap** — when `name_from_email_v3()` returns None, `name_mismatch_check` never runs because there's no domain-derived name. GitHub name gets through with zero email connection verification. Fix: always run reverse check (GitHub surname in email?) even when domain extraction failed.

## Queries Used

```
need business funding, raise capital small business, business credit for startups,
small business grants, business expansion funding, new llc business credit,
startup business loan, equipment financing business, invoice factoring business,
minority business funding, veteran business loan, new business owner funding,
entrepreneur loan, corporate credit card startup, business credit building tips,
business funding options, how to get business loan, startup funding,
small business loan, business line of credit
```

All queried across 3 tags: comment, ask_hn, story.
