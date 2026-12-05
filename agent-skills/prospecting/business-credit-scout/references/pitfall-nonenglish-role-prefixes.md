# Pitfall — Non-English role prefixes (Aug 24 bank #29)

## The trap

`ROLE_PREFIXES` in `credit_scout_v3.py` is English-only. Spanish/Portuguese role
emails slip straight through and can even land as **grade-3 "founder" leads**, because
the founder-grade gate scores "surname in domain" = 3 without checking whether the
domain is a PERSONAL domain vs a COMPANY domain.

Example that slipped (bank #29, rejected post-insert):
- git name `Raul Nazca <comercial@nazcanetworks.com>`
  - `comercial` = "sales/commercial" (ES/PT role word) — was NOT in ROLE_PREFIXES
  - `nazcanetworks.com` = Nazca Networks (company), so the grade-3 gate misfired on "nazca"

## Fixes landed in credit_scout_v3.py

- `comercial`, `ventas` → ROLE_PREFIXES
- `nazca` → BRAND_WORDS

## General rule (recurring across banks)

`firstname@companyname.tld` where the company name doubles as a surname still fools the
grade-3 gate. When you see a role-looking local part (`comercial`, `ventas`, ...) on a
company domain, REJECT the lead and add BOTH the role word (→ ROLE_PREFIXES) and the
company token (→ BRAND_WORDS).

## Watch-list for non-English SMB repos (FacturaScripts, coreBOS, Dolibarr, Sugar/vTiger forks)

Role words: `comercial`, `ventas`, `atencion`, `contato`, `faturamento`, `vendas`,
`suporte`, `soporte`, `finanzas`, `rh`, `socios`, `dpto`.

## Related — fresh-repo discovery refinement (bank #29)

Broad keyword search (`search/repositories?q=<niche>`) is dominated by 0–2★ college
capstones. Better: start from a checklist of well-known ESTABLISHED open-source business
software and run each through `list_mined_repos.py` to surface the un-mined ones. Bank #29
pulled OrangeHRM (1.1k★), YetiForceCRM (1.8k★), IceHRM (723★), FacturaScripts (490★),
LibreBooking (790★), coreBOS (162★) — all fresh. Avoid products whose GitHub mirror is a
single-maintainer stub (timetrex/TimeTrex and ChromisPos/ChromisPOS returned 1 author line
each — the real products live on SourceForge/self-host; retire them).
