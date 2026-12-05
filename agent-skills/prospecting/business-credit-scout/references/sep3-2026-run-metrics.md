# Business Credit Scout — Sep 3, 2026 Run Metrics

## Summary
- **Total prospects inserted**: 13
- **HN comment search** (`credit_scout_hn.py`): 3 inserted
- **GitHub cache harvest** (`credit_scout_followup_harvest.py`): 10 inserted

## HN Search Results (3 new)
| ID | Name | Email | HN Author |
|----|------|-------|-----------|
| 288584698 | Leif Hancox-li | damianjobsites+hn@gmail.com | boltzmann-brain |
| 288584699 | Clay Mcleod | clay.mcleod@stjude.org | clmcleod |
| 288584700 | Amber Auslander | amber.auslander@matterhaul.com | amberauslander |

**Dedup skips**: 5 emails already in DB (bcraig@attentive.com, david@exe.dev, jjay+orangesite@enrollment123.com, william@theflip.museum, kushagra@usealmanac.com)

## GitHub Cache Harvest Results (10 new, all Grade 3)
| ID | Name | Email |
|----|------|-------|
| 288584711 | Bram Schoenmakers | me@bramschoenmakers.nl |
| 288584712 | Ruslan Devsaider | me@devsaider.ru |
| 288584713 | Moshe Kaplan | me@moshekaplan.com |
| 288584714 | Thane Gill | me@thanegill.com |
| 288584715 | Tony Roman | me@tonyroman.us |
| 288584716 | Michael Hirt | michael@hirt.id.au |
| 288584717 | Michał Margula | michal@margula.pl |
| 288584718 | Mischa Smitten | mischa@tersmitten.nl |
| 288584719 | Michael Nguyen | mnguyen@mnguyen-mbp.lan.suitabletech.com |
| 288584720 | Morgan Henreaux | morgan@henreaux.com |

**Pipeline stats**:
- 23 cached repos discovered (`/tmp/bizcredit_repos46` + `/tmp/bizcredit_repos_fresh`)
- 2,481 unique valid emails extracted
- 511 founder-grade candidates (grade ≥ 2)
- 103 skipped (already existed in DB)

## Cache Repos Harvested
**Bank #46** (Aug 28): Cacti/cacti, MISP/MISP, Security-Onion-Solutions/securityonion, TheHive-Project/TheHive, froxlor/froxlor, librenms/librenms, munin-monitoring/munin, oetiker/SmokePing, serghey-rodin/vesta

**Fresh bank** (Aug 29): DoliCloud/SellYourSaas, HybirdCorp/creme_crm, InvoiceShelf/InvoiceShelf, Part-DB/Part-DB-server, TheWebFosters/project-camp, crater-invoice-inc/crater, fjykTec/ModernWMS, krishkhinchi/Odoo_Clone, luckyshot/CRMx, namespace-ee/upcount, open-condo-software/condo, open-mercato/open-mercato, piratuks/invoice-builder, stemword/php-inventory-management-system

## Trend Note
HN saturation accelerating: 7 prospects (Aug 29) → 3 prospects (Sep 3). GitHub cache harvest remains primary workhorse (20/28 prospects on Aug 29, 10/13 today).