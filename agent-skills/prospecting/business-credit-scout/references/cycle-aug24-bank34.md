# Cycle Aug 24 (cron #6) — Bank #34 (PM / spreadsheet-db / CMS / BI / doc-mgmt / groupware / firewall / BIM)

**Bank theme:** fresh established community repos in business-owner verticals the
prior 33 banks skipped — project management (Leantime), self-hosted
spreadsheet-database (Grist), live-chat/helpdesk (Live Helper Chat), flat-file
CMS (Statamic + WinterCMS), business intelligence (Frappe Insights), document
management (Mayan EDMS, Papermerge, OpenKM, Documize), groupware (SOGo),
firewall/MSP (OPNsense), construction BIM (BIMserver). All 13 verified NEW via
`list_mined_repos.py` + `git ls-remote` ref count.

**Repos (13):**
Leantime/leantime (1827), gristlabs/grist-core (1689),
LiveHelperChat/livehelperchat (861), Statamic/cms (8007),
wintercms/winter (1037), frappe/insights (921), mayan-edms/Mayan-EDMS (58),
inverse-inc/sogo (742), opnsense/core (3771), opensourcebim/BIMserver (438),
ciur/papermerge (152), openkm/document-management-system (204),
documize/community (302).

**Results:**
- 13/13 repos cloned (full history, `--filter=blob:none --no-checkout`).
- Author-line scale: opnsense/core 30,969, inverse-inc/sogo 19,010,
  Statamic/cms 17,937, mayan-edms 11,880, LiveHelperChat 10,953,
  Leantime 9,492, wintercms 7,991, grist-core 5,282, frappe/insights 5,302,
  BIMserver 5,119, papermerge 2,290, documize 1,855, openkm 293.
- 1,458 unique valid emails → 324 founder-grade (grade>=2) → 11 inserted
  (12 attempted, 1 skipped as already-exists).

**All 11 inserted leads are grade-3** (personal domain, surname-in-domain — the
strongest founder signal). IDs 263427856, 263427860–263427869 (IDs 263427857–859
skipped by the global sequence, consumed by concurrent scouts).

| id | name | email | domain signal |
|----|------|-------|---------------|
| 263427856 | Adet Kineyev | adet@kineyev.com | kineyev.com |
| 263427860 | Alex Goodkind | alex@goodkind.io | goodkind.io |
| 263427861 | Alexander Heyner | alex@heyner.dev | heyner.dev |
| 263427862 | Alexander Guth | alexander@familie-guth.com | familie-guth.com |
| 263427863 | Alexander Jensen | alexander@jensen.dev | jensen.dev |
| 263427864 | Alexander Solovyov | alexander@solovyov.net | solovyov.net |
| 263427865 | Alexander Sulfrian | alexander@sulfrian.net | sulfrian.net |
| 263427866 | Anderson Woss | anderson@woss.eng.br | woss.eng.br |
| 263427867 | André Rodier | andre@rodier.me | rodier.me |
| 263427868 | Andreas Schantl | andreas@schantl.io | schantl.io |
| 263427869 | Andrew Haine | andrew@andrewhaine.co.uk | andrewhaine.co.uk |

**Post-insert verification — 0 junk, all clean.** `git log` grep confirmed
name↔email match for all 11. Anderson Woss is the only 3-part name in the raw
git display (`Anderson Carlos Woss`) — the middle name "Carlos" was dropped; the
inserted first/last match the email (`anderson@woss.eng.br`, surname "Woss" in
domain), so this is a correct extraction, not a mis-order. André Rodier stored
with the accented first name correctly.

**Discovery notes:**
- Ultra-niche verticals (funeral home, marina, brewery, towing, pest control,
  lawn care, salon, auto repair, contractor estimating) returned ZERO
  established open-source community repos — these verticals are proprietary-
  dominated. Do NOT re-attempt those searches.
- `getgrist/grist` and `gristlabs/grist` are wrong names — the live repo is
  `gristlabs/grist-core`. `jodogne/Orthanc` (27 refs) is too thin to bank;
  `orthanc-server/orthanc` returns 0 refs (repo moved/renamed).
- Skipped mega-repo dev-heavy: wikimedia/mediawiki, grafana/grafana,
  CollaboraOnline/online, signalwire/freeswitch (all previously noted).
- Vertical-specific brand tokens added to JUNK_EXTRA this cycle: leantime,
  grist, gristlabs, livehelperchat, statamic, wintercms, winter, frappe,
  insights, mayan, edms, sogo, opnsense, bimserver, bim, papermerge, openkm,
  documize.
