# General Scout — TX CATECH Targeted Scrape Pattern

## Overview
TX CATECH (Texas Child Nutrition and Food Services) datasets on data.texas.gov
contain person names + emails for school nutrition program contacts across Texas.
After initial scrape, new lead yield drops to ~0.05% (1 per 2,000 personal emails).

## Dataset Field Patterns

### Pattern A: first_name, last_name, email_address (BEST yield)
- Dataset: gmd3-bnrd (50K rows)
- Personal email rate: ~25% in sample
- Emails: mix of .com (personal) and .org (institutional)
- Example: ZUZANA WHITELAW <szuzana2001@hotmail.com>, Analie Lozano <analie_lozano@yahoo.com>

### Pattern B: ceadministratorfirstname, ceadministratorlastname, ceadministratoremail
- Datasets: shjz-5r49, fiuw-37jg, gxdu-rsbb, wfet-4eiw, n8ax-73d4, mjnz-xwcy, pgyj-5euh, etc.
- Personal email rate: ~10-20% (mostly .edu/.org/.net institutional)
- All fields are CATECH admin naming convention (ce* prefix)

### Pattern C: first_name, last_name, email
- Dataset: xgca-u3qh (466 rows)
- Mostly institutional emails (.gov, .org)

## Scripts
- /tmp/tx_targeted.py — scrapes 4 datasets, inserts with DB dedup guard
- /tmp/tx_scrape.py — broader version checking 15+ TX CATECH datasets
- Source tag: general-scout:licensing-board

## Results (Sep 18)
- Personal emails checked: 30,640 across 4 datasets
- Already in DB: 30,639 (99.99%)
- New inserts: 1 (FIRASATH MIRZA <info.kkms@gmail.com> from gxdu-rsbb)

## Quality Flag
info.kkms@gmail.com has role prefix "info." — should be rejected per ROLE_LOCAL_RE
but TX CATECH script uses simpler personal-domain check only. Manual review needed.
