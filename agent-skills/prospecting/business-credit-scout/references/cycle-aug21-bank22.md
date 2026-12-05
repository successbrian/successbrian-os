# Cycle Aug 21 cron #3 — Bank #22 (non-OCA business-owner repos)

## Pivot
OCA exhausted (bank #21). Pivoted to **non-OCA business-owner-facing repos** — accounting/CRM/POS/ERP/SMB.
Committers here are business owners, integrators, and SMB software operators (founder-grade signal).

## Repos mined (15, all full-history `--filter=blob:none --no-checkout`)
| Repo | Stars | Authors |
|------|-------|---------|
| Dolibarr/dolibarr | 7527 | 1438 |
| SuiteCRM/SuiteCRM | 5680 | 366 |
| opensourcepos/opensourcepos | 4354 | 298 |
| ever-co/ever-gauzy | 4341 | 179 |
| akaunting/akaunting | 10079 | 150 |
| idurar/idurar-erp-crm | 8686 | 116 |
| frappe/books | 4891 | 112 |
| krayin/laravel-crm | 23696 | 86 |
| ledgersmb/LedgerSMB | 558 | 72 |
| arrobalytics/django-ledger | 1373 | 29 |
| lsfusion-solutions/mycompany | 317 | 21 |
| evan361425/flutter-pos-system | 596 | 11 |
| inshop/inshop-crm-api | 258 | 8 |
| poowf/invoiceneko | 268 | 7 |
| redragon1985/redragon-erp | 368 | 3 |

Total: 2875 unique `%an <%ae>` lines → 987 after filter → 409 already in DB → 578 new → inserted 10 founder-grade.

## Inserted (10 founder-grade — personal domain = surname match, clean first+last)
ids 245678694–245678704 (id 245678695 consumed by concurrent pipeline).
Tags: `business_credit, entrepreneur, founder`. Source `credit-scout`.

## Pitfalls / notes this cycle
- Non-OCA business repos yield well — Dolibarr/SuiteCRM/opensourcepos are the big pools. Next cycle: re-mine these at deeper depth OR expand to more non-OCA business repos (firefly-iii, invoice-ninja, kimai, grocy, mautic, twenty, cal.com, Documenso, etc. — none mined yet).
- Residual junk caught by scoring: `Dark Assazi` (pseudonym), `dimon daemon` (junk surname), `ESG Hendry` (acronym first name), `Ethan Horseshoe` (noun surname), `Chiraq Bookstore`/`Inovea Conseil` (company-as-name). Consider adding `dark`,`daemon`,`horseshoe`,`bookstore` to JUNK_WORDS / company-name guards next cycle.
- `mail@`/`github@`/`hello@` on surname-matching personal domains = acceptable personal signal (per skill), but preferred `firstname@` where available.
