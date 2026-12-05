# Aug 17, 2026 — Cron Session — GitHub Bank #9

## Summary
- **659 leads inserted** from bank #9 (ecommerce / helpdesk-support / church-nonprofit / inventory / marketing-automation / CRM / invoicing / personal-CRM / kanban-PM repos). Highest single-bank yield to date, beating bank #8 (182).
- **8 junk/bot records rejected post-insert** (marked status='rejected'): `Why So <whysoawesome0207@gmail.com>`, `Issues Bookin <issues.bookin@gmail.com>`, `Rich Robot <code.commits@artfulrobot.uk>`, `Rich Robot <forums@artfulrobot.uk>`, `Davidvan Bespoke <davidvan.bespoke@gmail.com>`, `Pmarg Midtsveen <erikmidtsveen@tutanota.com>`, `Davidrjr Konadave <davidrjr.konadave@gmail.com>`, `Mads Mitchell <user@user.com>`.
- **Net: 651 clean leads.** DB total credit-scout: 2501 → 3160 (659 new).

## Bank #9 repos (20, all cloned OK)
Ecommerce: `PrestaShop/PrestaShop`, `opencart/opencart`, `shopware/shopware`, `bagisto/bagisto`, `OpenMage/magento-lts`, `osCommerce/oscommerce2`.
Support/helpdesk: `osTicket/osTicket`, `freescout-helpdesk/freescout`, `zammad/zammad`, `opensupports/opensupports`.
Church/nonprofit/membership: `ChurchCRM/CRM`, `civicrm/civicrm-core`, `monty5811/apostello`.
Inventory: `inventree/InvenTree`.
Marketing automation / CRM: `mautic/mautic`, `yetiforcecompany/yetiforce`.
Invoicing: `solidinvoice/solidinvoice`, `crater-invoice/crater`.
Personal CRM / kanban PM: `monicahq/monica`, `wekan/wekan`.

## Yield by source (top contributors)
- **civicrm/civicrm-core** (39866 author lines) — dominant: CiviCRM consultants/integrators (compucorp.co.uk, agileware.com.au, jmaconsulting.biz, aghstrategies.com, systopia.de, thirdsectordesign.org, megaphonetech.com, skvare.com) — ~300 leads. Nonprofit CRM consultants = prime SMB/independent-consultant prospects.
- **PrestaShop/PrestaShop** (47580) — PrestaShop S.A. employees + many agency/freelance contributors (lp-digital.fr, ccdagency.com).
- **mautic/mautic** (20283) — Mautic contributors, marketing-agency/consultant-heavy.
- **osTicket** (4104) — helpdesk contributors + SMB IT consultants.

## Quality notes
- 16 leads already picked up by downstream enrichment within minutes (`processing`), 4 `no_contact_found` — pipeline healthy and fast.
- Many corporate-domain emails (prestashop.com, mautic.org, compucorp.co.uk, wikimedia.org) — employees/consultants at SMB software/consulting firms. Accepted per throughput>purity philosophy; downstream MSV/holehe refines.

## New Pitfalls Discovered
1. **`user@user.com` placeholder slips through valid_email (bank #9):** The v3 `valid_email()` junk-word list does not contain `user`, so `user@user.com` (a literal placeholder git committer email) passed. Also `whysoawesome0207@gmail.com` → "Why So" (joke name), `code.commits@artfulrobot.uk` / `forums@artfulrobot.uk` → "Rich Robot" (bot), `issues.bookin@gmail.com` → "Issues Bookin" (garbage). All 8 rejected post-insert. **Fixes to apply to v3:** (a) reject `local=='user'` with non-provider domain, or add `user@user` to a placeholder check; (b) add `robot`, `so`, `bespoke`, `bookin` to BARE_BOT / BRAND_WORDS / SHORT_NON_SURNAMES respectively. bank9.py already added `+ci`/`+bot`/`+build`/`+deploy`/`+release`/`+robot`/`+automation`/`+ops`/`+actions` as BOT_LOCAL_SUFFIX (bank #8 lesson), but `code.commits@` and `forums@` role aliases still slipped — consider `commits`/`forums` role-prefix detection.
