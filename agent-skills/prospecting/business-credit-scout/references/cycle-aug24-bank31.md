# Cycle Aug 24 (cron #3) — Bank #31 (library / museum-archive / education / nonprofit / photography / coworking / IT-asset / clinical / hospital)

**Bank theme:** fresh established community repos in under-mined business-owner
verticals the prior 30 banks skipped — library systems (Evergreen ILS, VuFind),
museum/archive/digital-collections (CollectiveAccess Providence, Omeka S),
education LMS (Sakai), nonprofit fundraising (GiveWP), photography business
(Piwigo), coworking space management (Nadine), IT asset/DCIM management (Ralph),
clinical-trials/CRO (OpenClinica), hospital (Bahmni core).

**Repos (11, all verified NEW via `list_mined_repos.py` + `git ls-remote` ref-count):**
evergreen-library-system/Evergreen, vufind-org/vufind, collectiveaccess/providence,
omeka/omeka-s, sakaiproject/sakai, impress-org/givewp, piwigo/piwigo,
nadineproject/nadine, allegro/ralph, OpenClinica/OpenClinica, Bahmni/bahmni-core.

**Results:**
- 11/11 repos cloned (full history, `--filter=blob:none --no-checkout`).
- Author-line scale: sakai 66,199, Evergreen 49,075, givewp 31,148,
  collectiveaccess 21,511, piwigo 17,008, vufind 14,763, OpenClinica 12,774,
  ralph 12,861, omeka-s 7,436, nadine 4,058, bahmni-core 3,247.
- 1,168 unique valid emails → 178 founder-grade (grade>=2) → 11 inserted, 1 skipped.

**All 11 inserted leads are grade-3** (personal domain, surname-in-domain — the
strongest founder signal). IDs 263236300–263236310.

**Post-insert verification — 0 junk, all clean.** `git log` grep confirmed
name↔email match for every lead. Two borderline-but-clean notes:
- `Christopher R. Maden <crism@maden.org>` — inserted as "Christopher Maden"
  (middle initial dropped); surname "Maden" in domain. Clean.
- `Claudio Sanches <contato@claudiosanches.com>` — local part `contato`
  ("contact" in PT) but domain `claudiosanches.com` carries the full personal
  name; grade-3 gate fired correctly (same exemption as bank30's `developer@`).
- `Cory Webb <cory@corywebbmedia.com>` — "Cory Webb Media" personal-brand domain;
  surname "Webb" in domain, git author name "Cory Webb" confirmed. Clean.
- `Andrew Poland <andrew@poland.cx>` — surname "Poland" is a country name but
  also a legitimate surname; own domain `poland.cx` + git name confirmed.

**Discovery note:** several hand-recalled owner/repo names were DEAD on GitHub:
`evergreen-ils/Evergreen` (0 refs — real org is `evergreen-library-system`),
`tecnoteca/cmdbuild` (0 refs), `gnuhealth/gnuhealth` (0 refs — GNU Health hosts
on Codeberg, not GitHub), `frontaccounting/frontaccounting` (0 refs —
FrontAccounting is SourceForge-only), `vanilla/vanilla` (0 refs — Vanilla Forums
went proprietary), `openbravo/openbravo` (3 refs — stub/redirect, too thin).
`emreeren/SambaPOS-3` (55 refs) and `nadineproject/nadine` (92 refs) are
small/niche — nadine kept for the coworking vertical, SambaPOS skipped as
single-maintainer. **Always `git ls-remote` (ref count) to verify existence AND
community size before banking; name-from-memory is unreliable.**

**Retired from future banks:** none new (all 11 cloned). Dead org/renamed names
above should not be re-attempted.
