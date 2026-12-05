# Cycle Aug 24 (cron #4) — Bank #32 (fleet/GPS / library ILS / invoicing / e-commerce / PIM-DAM-CMS / helpdesk / survey)

**Bank theme:** fresh established community repos in under-mined business-owner
verticals the prior 31 banks skipped — fleet/GPS tracking (Traccar), library
ILS (Koha — Evergreen/VuFind were bank #31, Koha is the other major ILS),
invoicing/billing (InvoicePlane), .NET e-commerce platform (nopCommerce),
PIM/DAM/CMS (Pimcore), helpdesk/ticketing (osTicket), survey platform
(LimeSurvey). All 7 verified NEW via `list_mined_repos.py` + `git ls-remote`
(ref count as community-size proxy).

**Repos (7):**
traccar/traccar, koha-community/koha, invoiceplane/invoiceplane,
nopSolutions/nopCommerce, pimcore/pimcore, osticket/osticket,
limesurvey/limesurvey.

**Results:**
- 7/7 repos cloned (full history, `--filter=blob:none --no-checkout`).
- Author-line scale: koha 103,108, limesurvey 44,782, pimcore 32,389,
  nopCommerce 16,292, traccar 10,033, osticket 9,066, invoiceplane 3,815.
- 2,075 unique valid emails → 307 founder-grade (grade>=2) → 10 inserted.

**All 10 inserted leads are grade-3** (personal domain, surname-in-domain — the
strongest founder signal). IDs 263237226–263237231 and 263237242–263237245.

| id | name | email | domain signal |
|----|------|-------|---------------|
| 263237226 | Ace Suares | ace@suares.an | sua.res.an |
| 263237227 | Anton Victorson | anton@victorson.se | victorson.se |
| 263237228 | Attila Kinali | attila@kinali.ch | kinali.ch |
| 263237229 | Ben Walch | ben@walch.io | walch.io |
| 263237230 | Rodolfo Silva | contato@rodolfosilva.com | rodolfosilva.com (PT "contact" local) |
| 263237231 | Corey Sewell | corey@sewell.net.nz | sewell.net.nz |
| 263237242 | Dominik Pfaffenbauer | dominik@pfaffenbauer.at | pfaffenbauer.at |
| 263237243 | Fred Yankowski | fred@yankowski.com | yankowski.com |
| 263237244 | Justin Stark | fromgithub@justinjstark.com | justinjstark.com |
| 263237245 | Gabe Dunn | gabe@gabedunn.dev | gabedunn.dev |

**Post-insert verification — 0 junk, all clean.** `git log` grep confirmed
name↔email match for every lead. Two borderline-but-clean notes:
- `Justin J Stark <fromgithub@justinjstark.com>` — inserted as "Justin Stark"
  (middle initial dropped); local part `fromgithub` is a dedicated GitHub alias
  but the domain `justinjstark.com` carries the full personal name, so the
  grade-3 gate fired correctly (same exemption class as bank31's `contato@`
  and `developer@` personal-domain patterns).
- `Rodolfo Silva <contato@rodolfosilva.com>` — local part `contato`
  ("contact" in PT) but domain `rodolfosilva.com` carries the full personal
  name; grade-3 gate fired correctly.

**Discovery note:** several hand-recalled owner/repo names were DEAD/renamed on
GitHub and should not be re-attempted:
- `nopcommerce/nopcommerce` (0 refs — real org is `nopSolutions/nopCommerce`).
- `vtiger/vtiger` (0 refs — vtiger CRM no longer hosts on GitHub).
- `ofbiz/apache-ofbiz` (0 refs — Apache OFBiz moved off GitHub).
- `openedx/edx-platform` (49,560 refs) was considered but SKIPPED — top-tier
  mega-repo (bank #12 lesson: junk flood + DB saturation); education vertical
  already covered by Sakai (#31) and Moodle/Chamilo (#7/#10).

**Niche-keyword search lesson (recurring):** `chiropractic practice`,
`funeral home`, `pest control`, `hvac service`, `landscaping business`,
`trucking dispatch` searches returned college-final-year projects and
single-maintainer pet repos (0–50 stars) — same trap as bank #15. The winning
moves this cycle were (a) hand-picking established mid-size community repos in
known verticals and (b) confirming each with `git ls-remote` ref count before
banking. `self storage` keyword also confuses self-hosted-storage (cloudreve
etc.) with self-storage-facility software.

**Retired from future banks:** none new (all 7 cloned). Dead org/renamed names
above should not be re-attempted.
