# Business Credit Scout — Aug 14, 2026 Session

## Summary

**5 leads added** | DB total: 118 → 123 | Email yield: 4.7%

## Pipeline Stats

| Metric | Value |
|--------|-------|
| HN query terms used | 15 (all fresh, no Aug 12 overlap) |
| Tags per query | 4 (comment, ask_hn, story, show_hn) |
| Unique authors surfaced | 597 |
| Profiles checked | 568 |
| Emails found | 27 (4.7%) |
| GitHub primary match | 0 (0%) |
| Domain-based extraction | 7 recovered |
| Name mismatches (skipped) | 4 |
| Duplicates already in DB | 2 |
| Net yield | 5 leads (0.9% of profiles) |

## Fresh Query Terms (all new for Aug 14)

business credit card, small business loan, business credit vs funding, startup funding, need business funding, seeking investor startup, raise capital small business, how to get business loan, llc vs corporation, looking for cofounder, quit job start business, business bank account, sole proprietor llc, SBA loan, business line of credit

## Leads Found

| ID | Name | Email | HN User | Pool | Method |
|----|------|-------|---------|------|--------|
| 234960404 | Damian Manning | damian@manning.net | daegloe | story | github-daegloe |
| 234960410 | Eric Cheng | eric@chengeric.com | eh8 | show_hn | github-eh8 |
| 234960411 | Adrian Smith | adrian.m.smith@gmail.com | adrianmsmith | story | github-adrianmsmith |
| 234960412 | Max Klein | max@maxkle.in | maxklein | comment | github-maxklein |
| 234960413 | Manuel Lara | manuelflara@gmail.com | manuelflara | ask_hn | github-manuelflara |

**Pool split:** 2 story, 1 show_hn, 1 comment, 1 ask_hn

## Name-Mismatch Rejections (4 caught)

| HN User | Email | GitHub Name | Why |
|---------|-------|-------------|-----|
| koliber | yc@koliber.com | Krystian Cybulski | "Cybulski" ≠ domain "koliber" |
| mgkimsal | michael@kimsal.com | Kimsan San | "San" ≠ "Kimsal" |
| matt1 | matthew.h.mazur@gmail.com | matt hunter | "Hunter" ≠ "Mazur" |
| jamii | jamie@scattered-thoughts.net | Jamie Brandon | "Brandon" ≠ domain |

## Duplicates Already in DB (2 skipped)

| Name | Email | Existing ID |
|------|-------|-------------|
| Josh Strange | josh@joshstrange.com | 234959087 |
| Aswin Mohan | hey@aswinmohan.me | 234959090 |

## New Filter Patterns Discovered

| Pattern | Example | Action |
|---------|---------|--------|
| `@mastodon.cloud` / `@mastodon.online` | `jdlshore: jamesshore@mastodon.online`, `DamnInteresting: damninteresting@mastodon.cloud` | Skip — social media federation, not business |
| `.on.hn@gmail.com` (leading dot) | `pizza: .on.hn@gmail.com` | Skip — HN throwaway account |
| `.s.robbins@gmail.com` (leading dot) | `tompccs: .s.robbins@gmail.com` | Skip — throwaway pattern |
| `username@gmail.com` (literal) | `bberenberg: username@gmail.com` | Skip — placeholder in HN profile |
| `mailer.me` disposable | `oftenwrong: sfir6i2z@mailer.me` | Skip — disposable email domain |

## Key Observations

- **GitHub primary pass hit ZERO for the first time.** 0/7 leads from direct HN-username-to-GitHub matching. The available pool is fully tapped.
- **Domain-based name extraction rescued all 7 leads.** Extracting first+last from email structure (e.g., `manuelflara@gmail.com` → "Manuel Flara") + broader GitHub derivations recovered every lead.
- **Comment pool contributed only 1 lead (14%)** — down from 40-57% in prior sessions. This may be query-term dependent.
- **Email yield continues declining:** 4.7% vs 6.3% (Aug 12), 6.3% (Aug 11), 8% (Aug 6). Known-email-havers list now at ~83 names, so the remaining pool is the long tail.
- **Pool saturation is real:** 597 authors surfaced, but the intersection of "has email" + "not already in DB" + "passes filter" is now below 1% of authors.
