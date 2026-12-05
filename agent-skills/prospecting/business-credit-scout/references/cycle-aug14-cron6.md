# Cycle Report — Aug 14 Cron #6 (fresh bank #6: vertical SaaS / SMB ERP / hospitality / field-service)

## Result
- **92 inserted**, 5 marked `status='rejected'` post-insert (university emails), 3 name-fixes applied → **87 net quality leads** (source=credit-scout, tag=business_credit).
- DB credit-scout total: 2,027 → 2,119 people (1,925 → 2,017 emails).
- Method: fresh 21-repo GitHub bank, parallel clone (`ThreadPoolExecutor` 6 workers, `--depth 120 --filter=blob:none`), `git log --all --format='%an <%ae>'`. Wall time 68s via `execute_code`.

## Bank #6 (fresh — NOT previously mined)
docassemble/docassemble, openlawlibrary/openlaw-ca, loftorbital/opencorporates,
alfio-event/alf.io, fossbilling/FOSSBilling, openedx/openedx-events,
gnukhata/gnukhata, idempiere/idempiere, metasfresh/metasfresh, apache/ofbiz-framework,
adempiere/adempiere, erpbrasil/erpbrasil, odoo-community/manufacture,
OpenOLAT/OpenOLAT, elabftw/elabftw, openboxes/openboxes, snipe/snipe-it,
inventree/InvenTree, floreantpos/floreantpos, aimeos/aimeos-laravel,
openacalendar/openacalendar.

## Clone failures (6, private/renamed/404 → git prompts for auth)
- loftorbital/opencorporates, docassemble/docassemble, openlawlibrary/openlaw-ca,
  gnukhata/gnukhata, odoo-community/manufacture, openacalendar/openacalendar.
  All returned `could not read Username for 'https://github.com'` (repo not found → auth prompt).
  Retire these names from future banks.

## High-signal SMB-ERP / consulting leads captured (spot-check)
- ADempiere / iDempiere / metasfresh contributor clusters (ERP consultants — independent SMB implementers):
  Yamel Senih, Carlos Ruiz, Horacio Miranda, Mario Calderon, Raúl Capecce, Dixon Martinez,
  Deepak Pansheriya, Trifon Trifonov, Victor Perez / Oscar Gomez (e-evolution.com ERP firm).
- InvenTree / Snipe-IT / OpenBoxes field-service & asset-management maintainers (SMB tool owners).
- HotWax Systems (Divesh Dutta, Mridul Pathak, Arun Patidar, Aditi Patel) — Apache OFBiz commerce specialists.
- Edunext / OpenCraft (openedx-events) — edtech SMB contributors.

## Junk caught (5, marked rejected — all university emails)
1. Devansh Vashisht (`devansh.vashisht.ug24@nsut.ac.in`) — `.ac.in` student (recurred from Aug 14 cron #3).
2. Sreecharan Desu (`o210008@rguktong.ac.in`) — `.ac.in` student.
3. Hare Om (`zawzawwin@ucsloikaw.edu.mm`) — `.edu.mm` (Myanmar uni), plus "Hare Om" is a chant phrase not a name.
4. Joël Pittet (`pittet@cs.ubc.ca`) — UBC CS host (grad/student).
5. Giannis Kapetanakis (`bilias@edu.physics.uoc.gr`) — university physics host.

## Name fixes applied (3 — COMPANY-FIRST git-author names)
- `Eevolution Perez` → `Victor Perez` (victor.perez@e-evolution.com — email local part is authoritative)
- `Eevolution Gomez` → `Oscar Gomez` (oscar.gomez@e-evolution.com)
- `Openup Bouissa` → `Sylvie Bouissa` (sylvie.bouissa@gmail.com)

## New pitfalls
1. **Education-domain 2LD gaps (recurred + expanded):** `valid_email` blocks `.edu`, `.gov`,
   `.mil`, `.ac.uk`, `.edu.au` but NOT `.ac.in`, `.ac.nz`, `.edu.mm`, or university HOST patterns
   like `cs.ubc.ca` and `edu.physics.uoc.gr`. Fixed in v3 `valid_email`: block `.ac.in`/`.ac.nz`
   and any `.edu.`/`edu.` domain segment. The `.ac.in` student gap was FIRST flagged Aug 14 cron #3
   but the fix never landed in the v3 script — this cycle it finally did.
2. **COMPANY-FIRST git-author name trap:** some repos set git author to `CompanyName First Last`
   (e.g. `Eevolution Perez`, `Openup Bouissa`). `valid_person_name` passes because "Eevolution"
   is a plausible alpha word. Fix in bank6: `company_first_guard()` — when the git name's first
   word equals the email domain root (≥4 chars), prefer `name_from_email_local(email)` over the
   raw git name. 3 records corrected this cycle.

## Notes
- `metasfresh/metasfresh` and `adempiere/adempiere` are very large (5,442 / 4,915 author lines) —
  `--depth 120` surfaces long-tail ERP consultants without excessive clone time.
- The vertical-SaaS + non-English-SMB-ERP niches are RICH and mostly unmined — recommend another
  1-2 banks here before rotating. Next fresh bank ideas: field-service/home-services
  (`home-assistant`-adjacent business tools, `zammad` done), restaurant/hospitality POS
  (`restaurant`-topic repos), non-English ERP (`erpnext` forks, `odoo` localizations), dental/vet
  practice (`openemr/openemr`, `librehealth`), and pharmacy (`openmrs`-adjacent).
