# Cycle Aug 24 (cron #5) — Bank #33 (manufacturing / radio / office-suite / eye-clinic / CMS / BI)

**Bank theme:** fresh established community repos in business-owner verticals
the prior 32 banks skipped — manufacturing/supply-chain planning (frePPLe),
web-radio management (Azuracast), radio broadcast automation (LibreTime),
office-collaboration/document suites (ONLYOFFICE Community + DocumentServer),
ophthalmology/eye-clinic EPR (OpenEyes), enterprise CMS/publishing (Plone),
business intelligence (Redash). All 8 verified NEW via `list_mined_repos.py` +
`git ls-remote` ref count.

**Repos (8):**
frepple/frepple (294 refs), azuracast/azuracast (767),
libretime/libretime (2300), ONLYOFFICE/CommunityServer (170),
ONLYOFFICE/DocumentServer (406), AppertaFoundation/openeyes (220),
plone/plone (404), getredash/redash (5351).

**Results:**
- 8/8 repos cloned (full history, `--filter=blob:none --no-checkout`).
- Author-line scale: openeyes 34,385, libretime 19,383, frepple 11,834,
  azuracast 8,730, redash 8,366, plone 2,060, DocumentServer 546,
  CommunityServer 144.
- 820 unique valid emails → 168 founder-grade (grade>=2) → 10 inserted.

**All 10 inserted leads are grade-3** (personal domain, surname-in-domain — the
strongest founder signal). IDs 263347420–263347428 and 263347487.

| id | name | email | domain signal |
|----|------|-------|---------------|
| 263347420 | Andrew Mleczko | andrew@mleczko.net | mleczko.net |
| 263347421 | Anthony Linsday | anthony@linsday.net | linsday.net |
| 263347422 | Arjan Scherpenisse | arjan@scherpenisse.net | scherpenisse.net |
| 263347423 | Buster Neece | buster@busterneece.com | busterneece.com (Azuracast founder) |
| 263347424 | Chris Raettig | chris@raettig.org | raettig.org |
| 263347425 | David Glick | david@glicksoftware.com | glicksoftware.com (Plone dev) |
| 263347426 | Davor Spasovski | davor@spasovski.net | spasovski.net |
| 263347427 | David Brenneman | db@davidbrenneman.com | davidbrenneman.com |
| 263347428 | Edward Sharp | edward@edwardsharp.net | edwardsharp.net |
| 263347487 | Eran Kampf | eran@ekampf.com | ekampf.com |

**Post-insert verification — 0 junk, all clean.** `git log` grep confirmed
name↔email match for every lead (two had lowercase git display names — "chris
raettig", "edward sharp" — but inserted names are correctly capitalized). No
company-name-as-surname, abbreviated-name, family-first-order, or role-word
first-name false positives.

**Discovery notes:**
- Dead/skipped candidates: `CollaboraOnline/online` (14680 refs — mega dev-heavy
  @collabora.com/@libreoffice.org flood), `signalwire/freeswitch` (2175 refs —
  VoIP dev-heavy @signalwire.com flood), `openunderwriter/openunderwriter`
  (2 refs = stub), `projeqtor/projeqtor` (1 ref = wrong owner/dead).
- Redash (5351 refs) was the only large/dev-heavy repo banked; it still
  contributed founder-grade leads (Eran Kampf, eran@ekampf.com) from the
  community-contributor long tail, so the founder-grade gate held up.
- Vertical-specific brand tokens added to JUNK_EXTRA this cycle: azura,
  azuracast, libretime, frepple, plone, redash, getredash, onlyoffice,
  openeyes, apperta — prevents repo-name/org-name fake surnames from these
  verticals.
