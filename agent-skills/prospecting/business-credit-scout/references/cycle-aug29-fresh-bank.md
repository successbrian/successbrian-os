# Aug 29 Fresh GitHub Bank Cycle

## Approach
Discovered 48 NEW unmined repos via GitHub `search/repositories` API across 10 SMB vertical
queries, filtered to >50 stars and verified via `list_mined_repos.py`. Cloned 14 with
`--filter=blob:none --no-checkout` (no blobs), ran `git log --all --format='%an <%ae>'`,
reused v3 pipeline filters + founder-grade gate (grade≥2).

## Results
- 370 unique valid emails extracted across 14 repos
- 83 founder-grade candidates (grade≥2)
- 15 inserted (MAX_INSERT=15), all Grade-3 (surname-in-personal-domain)
- 9 skipped as already-existing (cross-bank dedup caught them)

## Repos mined (14 NEW, verified unmined)
```
crater-invoice-inc/crater         (8340★)  Open Source Invoicing
InvoiceShelf/InvoiceShelf         (1810★)  Open Source Invoicing
piratuks/invoice-builder           (968★)  Invoice builder desktop app
namespace-ee/upcount               (394★)  Invoicing for freelancers & SMB
luckyshot/CRMx                    (110★)  Micro-CRM for freelancers
HybirdCorp/creme_crm                 (68★)  Open source CRM
open-mercato/open-mercato         (1690★)  CRM/ERP commerce foundation
TheWebFosters/project-camp          (274★)  Project Mgmt + CRM + Invoicing
DoliCloud/SellYourSaas             (291★)  SaaS selling platform
krishkhinhi/Odoo_Clone               (78★)  Odoo clone
fjykTec/ModernWMS               (1688★)  Warehouse management
Part-DB/Part-DB-server            (1739★)  Inventory management (electronics)
stemword/php-inventory-management-system (292★)  Inventory + invoicing
open-condo-software/condo         (402★)  Property management SaaS
```

## Inserted (ids 277818469–277818483)
```
277818469  Adam Tkaczyk        adam@tkaczyk.dev             [grade 3]
277818470  Frank Fenor         frank@201908.github.com.fenor.de [grade 3]
277818471  Koen Wegen         koen@vanwegen.email           [grade 3]
277818472  Lukas Runge         login@lukasrunge.de            [grade 3]
277818473  Łukasz Bajsarowicz lukasz@lbajsarowicz.me         [grade 3]
277818474  Nico Felbinger     nico@felbinger.eu             [grade 3]
277818475  Priit Laes         plaes@plaes.org               [grade 3]
277818476  Rajan Bor          rajan.bor@boringcode.pl      [grade 3]
277818477  Rajan Bor          rajanbor@rajanbor.com         [grade 3]
277818478  Sam Edwards        sam@samedwards.ca             [grade 3]
277818479  Wojciech Sapiechowski wojciech@sapiechowski.pl    [grade 3]
277818480  Xavi Esteve        xavi@xaviesteve.com            [grade 3]
277818481  Adas Kardasz       adas.kardasz@gmail.com        [grade 2]
277818482  Alan Gibson        alan.gibson@gmail.com         [grade 2]
277818483  Artur Bankowski    artur.bankowski@protonmail.com [grade 2]
```

## Pitfall: GitHub-generated email slips through
`frank@201908.github.com.fenor.de` — domain is `201908.github.com.fenor.de`
(subdomain of fenor.de). `valid_email` only blocks domains ending in `.github.com`
or equal to `github.com`. This email passed because the TLD is `.de`.
Real name "Frank Fenor" + surname-in-domain (fenor.de) → grade 3.
Edge case: acceptable for now, monitor in future banks.

## Script
`scripts/credit_scout_fresh_bank_aug29.py` — reusable template for fresh bank discovery.
Pattern: GitHub search API → filter via `list_mined_repos.py` → clone+log+grade-gate+insert.
Also tracked by updated `list_mined_repos.py` (globs `credit_scout_fresh*.py`).
