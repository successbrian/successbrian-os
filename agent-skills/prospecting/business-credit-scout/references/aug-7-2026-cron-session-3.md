# Business Credit Scout — Aug 7, 2026 (Third Cron Session)

## Cycle Stats
- **Queries:** 15 query terms × 3 tags (comment, ask_hn, story) = 45 HN API searches
- **Unique authors found:** 423
- **HN profiles checked:** 422
- **Candidates with emails:** 15 (3.6% yield)
- **Leads inserted:** 8 new
- **Duplicates skipped:** 1 (Santhosh Aditya — already in DB id=234971372)
- **Quality rejects:** 5 (no name resolvable)
- **DB total after session:** 153

## Query Terms Used (all fresh)
business credit for llc, startup credit card, how to build business credit, entrepreneur business credit, side hustle funding, business grant application, startup business credit card, small business owner funding, need business loan, new LLC funding, small business credit building, freelance business funding, startup financing options, business line of credit startup, first business loan

## Leads Inserted

| ID | Name | Email | Method |
|---|---|---|---|
| 234971383 | Daniel Markham | daniel@danielbmarkham.com | github_direct |
| 234971384 | Thomas Morton | tom@errant.me | github_derived_domain |
| 234971385 | Richard Hollerith | hruvulum@gmail.com | github_derived_local |
| 234971386 | Jaisen Mathai | jaisen@jmathai.com | github_direct |
| 234971387 | Oliver Hopcroft | oliverhopcroft@gmail.com | github_direct |
| 234971388 | Marc Bellingrath | marc@cartel.vc | github_derived_local |
| 234971389 | Samuel Bishop | hacker-news@techdragon.io | github_direct ⚠️ |
| 234971390 | Nick Karrasch | nickkarrasch@gmail.com | camelcase_salvage |

⚠️ Samuel Bishop: `hacker-news@` prefix is role-based, but GitHub confirmed real name.

## Rejected Leads

| Author | Email | Reason |
|---|---|---|
| GFischer | x..@gmail.com | Double-dot obfuscation — garbage |
| Nick5a1 | nickkarrasch@gmail.com | (Salvaged — CamelCase split to Nick Karrasch) |
| _xnmw | interpreterslogNOSPAM@protonmail.ch | NOSPAM → interpreterslog@protonmail.ch; GitHub returned org "Proton Mail" — brand reject |
| carlosjobim | merry.wing3467@fastmail.com | No name derivable |
| gradschool | eritead@dashborg.com | No name derivable |
| rtp4me | berkelley21@gmail.com | No name derivable |
| yummyfajitas | stucchio@gmail.com | No name derivable |

## New Pitfalls Discovered

1. **NOSPAM obfuscation**: `interpreterslogNOSPAM@protonmail.ch` — literal NOSPAM in local part. Strip before use.
2. **Double-dot garbage**: `x..@gmail.com` — user replaced real address with dots. No recovery.
3. **`hacker-news@` role prefix**: HN-specific role alias. Don't auto-reject if name verified.
4. **GitHub org-name trap**: `protonmail` GitHub user = organization "Proton Mail", not a person. Check GitHub `type` field.

## GitHub Recovery Analysis
- GitHub direct: 4/8 (50%) — recovered from 0% on Aug 14 with fresh terms
- GitHub derived: 3/8 (37.5%)
- CamelCase salvage: 1/8 (12.5%)
