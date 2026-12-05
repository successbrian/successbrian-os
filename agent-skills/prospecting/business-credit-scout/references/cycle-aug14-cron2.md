# Cycle Report — Aug 14 Cron #2 (fresh topic rotation: payroll/HR/POS/ecommerce/payment)

## Result
- **47 inserted**, 2 junk caught post-insert and marked → **45 net quality leads** (source=credit-scout, tag=business_credit).
- 22 repos cloned (`--depth 40 --filter=blob:none`), 7197 raw author lines, 301 unique valid emails → 163 already in DB, 91 no-name → 47 new.
- Yield: 0.65% of raw lines (lower than cron4's 3.4% because this bank is dominated by large org repos with many `users.noreply.github.com` and single-token usernames).

## Method
Rotated off the exhausted invoicing/accounting bank (cron3/cron4/aug14 banks all at depth 40).
Fresh bank across NEW topics: **payroll, HR, POS, ecommerce, payment, personal-finance, CRM** — none mined before.

## Repos mined (22)
odoo/odoo, frappe/hrms, orangehrm/orangehrm, opensourcepos/opensourcepos, saleor/saleor,
sylius/sylius, medusajs/medusa, vendure-ecommerce/vendure, btcpayserver/btcpayserver,
actualbudget/actual, gnucash/gnucash, simonmichael/hledger, moneymanagerex/moneymanagerex,
ghostfolio/ghostfolio, snipe/snipe-it, anuko/timetracker, pretix/pretix, SuiteCRM/suitecrm,
espocrm/espocrm, PrestaShop/PrestaShop, bagisto/bagisto, open-risk/OpenCPM

## Notable high-signal founders captured
- Raphael Michel (michel@pretix.eu, michel@rami.io) — **pretix founder**
- Lukas Bockstaller (bockstaller@pretix.eu) — pretix co-founder
- Richard Schreiber (schreiber@pretix.eu) — pretix core
- Michael Bromley (michael@michaelbromley.co.uk) — **Vendure founder**
- Simon Michael (simon@joyful.com) — **hledger author**
- Brady Wetherington (bwetherington@grokability.com) — Snipe-IT / Grokability
- Klaus Wich (kwich@awasna.de) — Actual Budget maintainer

Lower-priority but real: many @bitbag.pl / @bitexpert.de (Sylius agency devs), @pretix.eu team,
@sylius.com / @suitecrm.com / @salesagility.com employees. Keep but rank below founders.

## Junk caught (2) + root causes
1. **Open Risk** (openrisk@outlook.com) — `open-risk/OpenCPM` git author is the org "Open Risk", not a person.
   "open"/"risk" absent from BRAND_WORDS. → marked junk.
2. **Jainroshan Blip** (jainroshan785@gmail.com) — git author string is a GitHub username
   `jainroshan785-blip`; name_from_git_author split it into "Jainroshan"+"Blip" (fake surname).
   → marked junk.

## Pitfalls found this cycle
- **`ł` (U+0142) has no NFKD decomposition** — `encode('ascii','ignore')` drops it entirely, so
  "Michał Pysiak" → "Micha Pysiak" (l lost), "Michał Kaczmarek" → "Micha Kaczmarek". Emails real;
  MSV/enrichment will restore names. NOT a data-loss problem (unlike the Ş/ü NFKD fix which worked).
- **Username-shaped git author names** (`jainroshan785-blip`, `jkindly`) pass name_from_git_author
  when the local part looks like two words. Signal: hyphen+digit patterns, or single-token author
  name resolving via email fallback. Suggest adding a check: reject names where BOTH words come from
  a single hyphenated username token.
- **Org-owned repos yield org-name authors** (Open Risk, and previously "Open Risk" style). "open",
  "risk", "project", "foundation" — consider adding to BRAND_WORDS.

## Bank status / next
This payroll/HR/POS bank is fresh — re-mine at `--depth 200` next cycle for deeper history, OR
rotate to `topic:lending`, `topic:fintech`, `topic:microfinance`, `topic:bookkeeping` repos.
`odoo/odoo` at depth 40 only surfaced top contributors; a `--depth 200` pass there will surface
the long tail of Odoo consultants/partners (small-business owners) — high value for business credit.
