# Cycle Aug 24 — Bank #29 (HR/CRM/ERP/scheduling)

**Bank theme:** fresh established community repos the prior 28 banks skipped —
HR management (OrangeHRM, IceHRM, TimeTrex), CRM (YetiForceCRM, coreBOS),
Spanish ERP/invoicing (FacturaScripts), resource scheduling (LibreBooking), POS (ChromisPOS).

**Repos (8, all verified NEW via `list_mined_repos.py`):**
orangehrm/orangehrm, gamonoid/icehrm, timetrex/TimeTrex, YetiForceCompany/YetiForceCRM,
tsolucio/corebos, NeoRazorX/facturascripts, LibreBooking/librebooking, ChromisPos/ChromisPOS.

**Results:**
- 8/8 repos cloned (full history, `--filter=blob:none --no-checkout`).
- YetiForceCRM 39,207 author lines (largest), corebos 16,640, facturascripts 12,690, orangehrm 7,913.
- timetrex/TimeTrex + ChromisPos/ChromisPOS returned 1 author line each (effectively single-maintainer
  mirrors on GitHub — the real products live on SourceForge/self-host). Retire both from future banks.
- 332 unique valid emails → 33 founder-grade (grade>=2) → 12 inserted, 2 rejected post-insert.

**Post-insert verification — 2 junk caught & rejected (ids marked status='rejected'):**
1. `Raul Nazca <comercial@nazcanetworks.com>` — **company-name-as-surname + Spanish role prefix.**
   `comercial` = "sales/commercial" (Spanish role word) and `nazcanetworks.com` = Nazca Networks (company),
   so grade-3 gate misfired (surname "Nazca" in company domain, not personal domain).
   Fix: added `comercial`/`ventas` to ROLE_PREFIXES, `nazca` to BRAND_WORDS.
2. `Dfernandez Parking <dfernandez.parking@gmail.com>` — **English-noun surname from provider-domain dot-split.**
   `dfernandez.parking` split on `.` → "Parking" fabricated surname. Fix: added `parking` to JUNK_WORDS.

**10 clean leads inserted** (business owners/integrators/founders): 3 grade-3 personal-domain
(Daniel Harmsworth @harmsworth.nz, Kiko Jover @kikojover.es — strong owner signal), 7 grade-2 first.last free-mail.

**Filter hardening landed in credit_scout_v3.py:** `comercial`,`ventas` → ROLE_PREFIXES;
`nazca` → BRAND_WORDS; `parking` → JUNK_WORDS.

**Lesson:** grade-3 gate assumes "surname in domain = personal domain", but `firstname@companyname.tld`
where company name doubles as a surname (Nazca) still slips when the git author name carries it. Watch
Spanish/Portuguese role words (`comercial`, `ventas`, `atencion`, `contato`) — none were in ROLE_PREFIXES.
