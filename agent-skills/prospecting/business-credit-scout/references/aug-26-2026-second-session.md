# Aug 26, 2026 - Second Cron Session

## Summary
- **7 net leads** from 1,129 profile checks (0.62% net yield)
- **60 queries × 3 tags** = 180 searches across 3 batches
- **DB total:** 231 → 238

## New Leads Inserted

| ID | Name | Email | HN User | Source |
|----|------|-------|---------|--------|
| 235229941 | Nelu Platonov | nelu.platonov@gmail.com | nelup20 | domain_extraction |
| 235229942 | Jimmy Kaplowitz | jimmy@kaplowitz.org | jkaplowitz | github_primary |
| 235229943 | Tam Denholm | tam@projectnero.com | TamDenholm | hn_camelcase |
| 235229982 | Yossi Kreinin | Yossi.Kreinin@gmail.com | _yosefk | email_extraction |
| 235229983 | Silas Barta | sbarta@gmail.com | SilasX | github_primary |
| 235229984 | Noemi Titarenco | noemi.titarenco@gmail.com | noemit | email_extraction |
| 235229985 | Gordon Shephard | gordon@shephard.org | ghshephard | github_primary |

## Batch Breakdown

### Batch 1 (20 queries)
- 370 unique authors, 20 emails (5.4% email yield)
- **3 inserted:** Nelu Platonov, Jimmy Kaplowitz, Tam Denholm
- **5 already in DB:** John Wehr, Justin Lloyd, David Hicks, Alex Macgregor, Martin Seebach

### Batch 2 (20 queries)
- 422 unique authors, 9 emails (2.1% email yield)
- **0 net** — all 9 candidates quality-rejected:
  - Doug Gentrace (gentrace.ai = brand domain)
  - Chris Ceejayoz (ceejayoz.io = brand/pseudonym)
  - Gabe Kotsf (kotsf.com = brand domain)
  - Chris Judicata (judicata.com = legal tech company)
  - Tanya Tinfoil (tinfoil.sh = brand domain)
  - Nic Tymar (tymar.com = company domain)
  - +3 others already known

### Batch 3 (20 queries)
- 337 unique authors, 11 emails (3.3% email yield)
- **4 inserted:** Yossi Kreinin, Silas Barta, Noemi Titarenco, Gordon Shephard
- **4 domain-root-as-surname rejects:** Sean Aircada, Alan Breakrs, Rob Agfunder, Mike Aidscholar

### Salvage attempt
- David Hicks (david@hicks.id.au) recovered by combining local `david` + domain root `hicks` — already in DB
- m.schuster91@googlemail.com — surname `Schuster` extractable but first name `M` fails length check; no GitHub match found in time

## Quality Rejects
- **9 domain-root-as-surname:** gentrace, ceejayoz, kotsf, judicata, tinfoil, tymar, aircada, breakrs, agfunder, aidscholar
- **1 role prefix:** ceo@inDinero.com
- **2 disposable:** 6mac0wobz@mozmail.com (Firefox Relay), mozmail.com
- **1 corporate domain:** thomasp@block.xyz
- **2 pseudonym usernames:** SlyShy, scarface_74

## New Pitfalls Discovered
1. **Domain-root-as-surname BRAND_WORDS trap:** The `local + domain_root → surname` fallback path is the #1 source of garbage leads at current saturation levels. 9 of 17 candidates (53%) in this session were this pattern.
2. **Single-initial local-part dot-split trap:** `m.schuster91@googlemail.com` — Case 1 dot-split filters single-char `m`, loses surname. v4 Case 4 never activates (dots present).

## Queries Used (60 total, 3 batches of 20)

### Batch 1
business credit for freelancers, small business credit card rewards, startup business credit 2026, new business owner advice credit, how to build business credit fast, business credit for sole proprietor, startup funding options 2026, equipment financing startup, working capital for new business, business credit card no personal guarantee, invoice factoring small business, SBA loan startup, business line of credit new business, freelance to agency funding, revenue based financing startup, merchant cash advance vs loan, business expansion capital 2026, entrepreneur funding gap, minority business funding 2026, veteran small business loan

### Batch 2
business credit for startups, small business loan application, startup credit card no pg, new business owner funding, business credit building tips, entrepreneur business loan, how to get business funding, side hustle business credit, self employed business loan, business bank account credit, corporate credit for startup, new LLC business credit 2026, business financing options, sole proprietor credit card, startup working capital loan, small business expansion loan, business credit card compare, get business credit ein, independent contractor funding, micro business funding 2026

### Batch 3
business credit card for new LLC, startup business credit card no revenue, small business loan bad credit, business credit for food truck, startup working capital need, business credit consultant needed, need business funding fast, business line of credit denied, startup credit card 0% intro, business loan for sole proprietor, freelance business credit needed, business credit building EIN, LLC business credit separate, startup equipment lease financing, business acquisition funding, small business grant application, business credit card comparison, startup invoice factoring needed, business credit repair services, franchise business funding

## BRAND_WORDS Added
gentrace, tinfoil, judicata, ceejayoz, aircada, breakrs, agfunder, aidscholar, kotsf, tymar

## Known Email-Havers Added
nelup20, wehriam, jkaplowitz, TamDenholm, justinlloyd, amac, dsaffy, _yosefk, SilasX, noemit, ghshephard, mseebach
