# Cycle Aug 24 (cron #2) — Bank #30 (church / VoIP / event / hospital / ATS / CRM)

**Bank theme:** fresh established community repos in under-mined business-owner
verticals the prior 29 banks skipped — church management (Rock RMS), VoIP/telecom
(FusionPBX), event ticketing (eventyay, Hi.Events, eventmie), hospital/EHR
(HospitalRun, hospital-management-emr), recruiting/ATS (OpenCATS), CRM (X2CRM).

**Repos (9, all verified NEW via `list_mined_repos.py` + `git ls-remote`):**
SparkDevNetwork/Rock, fusionpbx/fusionpbx, fossasia/eventyay,
HiEventsDev/Hi.Events, classiebit/eventmie, hospitalrun/hospitalrun-frontend,
opensource-emr/hospital-management-emr, opencats/OpenCATS, X2Engine/X2CRM.

**Results:**
- 9/9 repos cloned (full history, `--filter=blob:none --no-checkout`).
- Author-line scale: Rock 50,633, fusionpbx 34,811, eventyay 21,874,
  hospitalrun 6,821, X2CRM 1,425, Hi.Events 1,620, OpenCATS 1,160.
- 887 unique valid emails → 177 founder-grade (grade>=2) → 12 inserted, 0 skipped.

**All 12 inserted leads are grade-3** (personal domain, surname-in-domain — the
strongest founder signal). No grade-2 free-mail leads made the top-12 cut this
cycle because the grade-3 pool was deep. IDs 263171864–263171875.

**Post-insert verification — 0 junk, all clean.** `git log` grep confirmed
name↔email match for every lead (no company-name-as-surname, no role-word
surnames, no pseudonyms). Two borderline-but-clean notes:
- `David Turner <david@azturners.com>` — `azturners.com` = AZ + "Turners" (Turner's
  in Arizona); git author name is "David Turner" so it's a personal domain, not a
  company. Accepted.
- `Timothy Willey <developer@timothywilley.net>` — local part is the role word
  `developer` but the domain `timothywilley.net` carries the full personal name;
  grade-3 gate (surname-in-domain) fired correctly.

**Discovery note:** unauthenticated GitHub `search/repositories` is heavily
polluted with college capstones/privacy-policy junk. The reliable path for a new
bank was: (1) name established open-source business projects from known verticals,
(2) `git ls-remote` to verify existence + ref-count as a community-size proxy,
(3) `list_mined_repos.py` for dedup. Several hand-recalled names were DEAD/renamed
(`SparkDevelopmentNetwork/Rock`→`SparkDevNetwork/Rock`, `jlawyer-org/jlawyer`,
`opensis/OpenSIS`, `orangescrum/orangescrum`); verify owner/repo before banking.

**Retired from future banks:** none new this cycle (all 9 cloned). `care2x/care2x`
(7 refs, dormant) and `kirilkirkov/Electronic-Invoicing-And-Warehouse-Management-System`
(3 refs, single-maintainer) were considered but excluded as thin-yield.
