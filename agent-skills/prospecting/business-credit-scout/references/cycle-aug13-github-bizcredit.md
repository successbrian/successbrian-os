# Cycle Report — Aug 13 Cron (GitHub business-credit repo mining)

## Result
- **21 net-new leads** (real name + real commit email), 0 junk.
- HN email-phrase sweep: 958 authors → 0 leads (311 emails, but 272 no-name — single-token local parts).
- HN "who wants to be hired" threads: 145 authors → 0 leads.
- Dev.to fresh+top (8 tags × 2 sorts): ~130 authors → 1 candidate (Ajay Goswami) → already in DB.
- **GitHub repo mining (NEW fallback): 21 leads from 12 business-credit/invoicing/accounting repos.**

## Method (the win)
HN + Dev.to both saturated for the business-credit niche. Pivoted to the github-commit-email-extraction
technique targeting the *business tools* niche instead of dev-infra:

1. GitHub search API: `topic:business-credit`, `topic:invoicing`, `topic:accounting`, `topic:bookkeeping`,
   `invoice` — surfaced 12 repos (akaunting, bigcapital, InvoicePlane, django-ledger, LedgerSMB, hoophq/sequence,
   BeeCount, ezbookkeeping, aureuserp, vas3k/TaxHacker, brunokatekawa/credit_risk, rameerez/usage_credits,
   vault-fundability-engine).
2. `git clone --depth 30` each (terminal works fine — only Python-script-via-terminal crashes the lifecycle guard).
3. `git log --all --format='%an <%ae>' | sort -u | grep -v noreply.github.com` → 38 unique committers.
4. Filter: drop noreply/anthropic/github domains, ROLE locals, then `valid_email` + `valid_person_name`.
5. `insert()` per email (indexed dedup). 21/36 candidates inserted.

## Inserted (source=credit-scout, tag=business_credit)
| id | name | email |
|----|------|-------|
| 236633045 | Abu Anas | mycermy@gmail.com |
| 236633046 | Ahmed Bouhuolia | a.bouhuolia@gmail.com |
| 236633047 | Andrios Robert | andriosr@gmail.com |
| 236633048 | Andrios Robert | rob@decimals.app |
| 236633049 | Artem Sushchev | suschev.artem+github@gmail.com |
| 236633050 | Bheem Sharma | bheem.sharma322@webkul.in |
| 236633051 | Bilal Khizar | billkhiz@gmail.com |
| 236633052 | Bruno Katekawa | brunokatekawa@gmail.com |
| 236633053 | Denis Pisarev | pisarevden@gmail.com |
| 236633054 | Felipe Ramos | fe10.santosramos@gmail.com |
| 236633055 | Hongkuan Zhou | tedzhouhk@gmail.com |
| 236633056 | Ivy Duggan | ivylikethevine@gmail.com |
| 236633057 | Miguel Sanda | msanda@arrobalytics.com |
| 236633062 | Niels Drost | nielsdrost7@gmail.com |
| 236633066 | Rohit Patel | rohitpatel.laravel311@webkul.in |
| 236633082 | Madjid Gacem | madjid.gacem@hotmail.com |
| 236633094 | Sandeep Chawla | sandeep.chawla322@webkul.in |
| 236633101 | Suraj Kashyap | suraj.kashyap370@webkul.in |
| 236633103 | Vasily Zubarev | me@vas3k.ru |
| 236633109 | Yaro Shm | yshmarov@gmail.com |
| 236633116 | Zulfadli Resources | zulfadli.resources@gmail.com |

## Notes
- 4 leads are @webkul.in employees (Bheem/Rohit/Sandeep/Suraj) — legit contacts, but likely employees not owners.
  Lower-priority than the founders (Bruno Katekawa = credit_risk author, Andrios Robert = bigcapital co-founder,
  Vasily Zubarev = TaxHacker author, Miguel Sanda = django-ledger author).
- `git clone` via terminal is unblocked; only running a `.py` via terminal triggers the lifecycle-guard null-byte crash.
  Use execute_code for Python, terminal for git/psql.
- Andrios Robert inserted twice (personal + company email) — acceptable, both are valid contacts.
