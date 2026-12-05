# Cycle #1177 Email Rejection Patterns — Reference

**Date:** 2026-09-16 | **Source:** Analysis of `is_bad_email()` in cycle1177_find_apply.py + rejected candidate data from 11 sources (394 total leads).

---

## Email Validation Gaps Discovered

The `is_bad_email()` function does NOT currently catch these patterns that caused rejections in Cycle #1177:

| Pattern | Example | Fix |
|---------|---------|-----|
| `.comm` TLD typos | `business.comm` | Add `domain.endswith('.comm')` check or add to JUNK_DOMAINS |
| `@theupsstore.com` | Franchise/PO Box | Add to JUNK_DOMAINS |
| `@store-[0-9]` subdomains | `store123.com` | Add regex `r'@store-\d+\.'` to is_bad_email() |
| `@[\d]+\.store` | Numeric .store subdomains | Add regex `r'@\d+\.store\b'` |

## Rejection Hierarchy (by impact)

1. **Free email providers** (~60-70% of rejections): gmail, yahoo, hotmail, aol, outlook, live, msn, icloud, me, mac, protonmail, inbox, gmx, comcast, verizon, earthlink, juno, bellsouth, sbcglobal, att, cox, rcn, etc.
2. **Government/municipal subdomains** (~15-20): @*.gov, @*.co.us, @*.ci.us, @*.lib.us, @*.k12.us, @*.isd.us, @HOUSTONPOLICE.ORG, @CHCP.EDU
3. **Corporate/employer domains** (~5-10): chase.com, cemex.com, slb.com, bankoftexas.com, atproperties.com, etc.
4. **Role/functional accounts** (~5): info@, support@, admin@, contact@, sales@, team@, noreply@, no-reply@
5. **Junk/special domains** (~3-5): paramount.com, hearst.com, yourdomain.com, example.com, test.com
6. **Malformed TLDs/typos** (~1-3): .comm, .k, .us.com, .app

## LSLBC LA Contractors — Fixable

LSLBC produced 0/100 in Cycle #1177 but is NOT dead. LA contractor DB has high concentration of employer join-error emails (ZULEMA.TORRES@HOUSTONPOLICE.ORG, AMANDA.CRUZ@CEMEX.COM). 2nd-highest prospect pool (1,491 fresh non-free).

**Fix**: Add LA employer domains to JUNK_DOMAINS + local-part name match check + increase candidates from 100 to 150. Expected yield after fix: 2-4 leads/cycle.

**Contrast with fastexpert_realtor**: LSLBC corruption is same class as cslb_contractors (works at 3/100) — just needs tighter filtering. fastexpert_realtor is genuinely structurally degraded (100% duplicate names).

---

Full analysis: `/home/agents/workspace/memory/cycle1177-analysis.md`
