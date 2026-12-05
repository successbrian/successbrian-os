# Aug 19, 2026 — Cron — GitHub Bank #14

## Summary
- **497 leads inserted** (472 net new after 25 junk marked `rejected`) from bank #14
  (business-owner-heavy practice-management & B2B back-office: medical/vet EHR,
  e-sign/contracts, invoicing & subscription billing, retail/restaurant POS,
  e-commerce platforms, farm/food ops, SMB ERP/CRM/CMMS).
- **16 of 20 repos cloned OK**; 4 gone/renamed (auth-prompt) — retire:
  `openvpms/openvpms`, `unicenta/opos`, `openfoodnetwork/openfoodnetwork`,
  `openmaint/openmaint`.
- **1456 unique valid emails** harvested; 497 inserted, 959 skipped (bot/role/junk/dup).
- DB total credit-scout: 4552 → 5049 (id range 238241333–238243510).

## Bank #14 repos (20, 16 cloned OK)
EHR/practice: `openemr/openemr` (300 — depth-capped), `openmrs/openmrs-core` (305),
`librehealthio/lh-ehr` (1202), `openvpms/openvpms` (GONE).
E-sign/contracts: `documenso/documenso` (300), `opensignlabs/opensign` (2459).
Invoicing/billing: `InvoicePlane/InvoicePlane` (424), `crater-invoice/crater` (1292),
`killbill/killbill` (2050), `billabear/billabear` (312).
POS: `floreantpos/floreantpos` (47), `unicenta/opos` (GONE).
E-commerce: `spree/spree` (1187), `sylius/sylius` (18357), `bagisto/bagisto` (5159).
Farm/food: `farmOS/farmOS` (750), `openfoodnetwork/openfoodnetwork` (GONE).
SMB ERP/CRM/CMMS: `dolibarr/dolibarr` (80558), `frappe/erpnext` (22973),
`openmaint/openmaint` (GONE).

## Yield notes
- **Mega-repos dominated yield but also dominated junk.** dolibarr (80K authors),
  frappe/erpnext (23K), sylius (18K) produced the bulk of the 497 leads, but their
  French/Indian committer bases surfaced many "Lastname Firstname" reversed names and
  company/role accounts. Bank #12's "prefer mid-size niche repos" lesson holds — the
  next bank should cap repo size more aggressively.
- **Founder/owner-grade leads surfaced:** Michael Smith (opencoreemr.com, OpenEMR lead),
  Iain Cambridge (billabear.com, Billabear founder), Michael Stenta (mstenta.net,
  farmOS founder), Paweł Jędrzejewski (sylius.org co-founder), Laurent Destailleur
  (teclib.com / destailleur.fr, Dolibarr founder).

## Junk caught post-insert (25 marked `rejected`)
Role/org-word surnames from company + team git accounts and pseudonyms:
`Toofff Development`, `Integration Society`, `Fixit Management`, `Articoder Team`,
`Accett Computacionales`, `Icfr Eirl` (EIRL = FR sole-proprietorship form),
`Jdeveloper Inxenio`, `Navneet Webkul`, `Ashif Laravel`, `Anis Programmer`,
`Prog Hasan`, `Minmg Peter`, `Pinky Crab`, `Koszykarz Kuba` ("koszykarz" = PL for
"basketball player"), `Slordef Vikamet`, `Cam Lafit`, `Icedo Anc`, `Ced Dall`,
`Seb Lassegue`, `Cilas Acms`, `Charlie Root` (root@), `Abosserelle Pub`,
`Thomas Tualaweb`.
Local/network-domain emails: `Iliès Benyahia <ilies@pop-os.localdomain>`,
`Jan Giebels <jg@jans-imac.fritz.box>`.

## Changes applied (landed in credit_scout_v3.py)
1. **`.localdomain` + `.fritz.box` added to local/intranet domain block** (2 leaks
   this cycle — mDNS and AVM-router hostnames are not public contacts).
2. **`root` added to ROLE_PREFIXES** (root@vm-tools.oeris.fr → "Charlie Root" leak).
3. **JUNK_WORDS extended** with bank #14 role/org words + pseudonyms: team, development,
   society, management, pub, eirl, programmer, prog, root, crab, webkul, laravel,
   inxenio, tualaweb, koszykarz, toofff, integration, accett, icfr, fixit, articoder,
   computacionales, slordef, vikamet, minmg, pinky.

## New pitfalls / notes
1. **`root@` is a role alias, not a name** — "Charlie Root" fabricated from `root@...`.
   `root` now in ROLE_PREFIXES.
2. **`.localdomain` and `.fritz.box` leak** — mDNS/AVM-router hostnames slip past the
   `.local`/`.lan`/`.home` block. Fixed by explicit suffix match.
3. **French/Indian "Lastname Firstname" git configs** produced many reversed names
   (Mazaud Thomas, Rossignon Gildas, Pilon David, etc.). Not rejected — they're real
   people — but name order is wrong. A "surname-first language" heuristic is a future
   improvement, not applied this cycle.
4. **Mega-repo junk ratio is high.** dolibarr/frappe-erpnext/sylius flooded the batch
   with company/team git accounts. Keep mega-repos out of future banks, or raise the
   JUNK_WORDS coverage before re-mining them.
