# Cycle #195 — Psychology Today Page 21 First Activation (Post-Restructuring)

**Date:** 2026-08-08
**Deployment:** 8 leads (#1986-#1993)
**Source:** Psychology Today Edina directory — page 21 first activation

## Page 21 Structure

Page 21 displayed 20 listing cards: 11 above-carousel + 9 below-carousel. Pagination confirmed to page 25+ with "..." continuation beyond. Directory remains at 600+ therapists. The post-#182 9-page restructuring did NOT limit total pages — the directory supports at least 25 pages via query parameters.

## Rotation Analysis

~40% rotation rate: 8 fresh from 20 cards. This is within the expected mid-tier re-rotation range (40-65% from Cycles #192-#194). The remaining 12 cards were already deployed from prior cycles: Maisa Boyte (#1528), Georgeanna Lewis (#1660), Ann Miskovich (#1835), Morgen Simpson (#1483), Kori Hennessy (#1509), Zoe C Johnson (#1495), Rachel O'Connor (#1599), Allison MacDonald (#1644), Lucy Erickson (#1603), Ryanne T Mellick (#1617), Margo Abrams, Sandra Streitman (#1489).

## Deployment Mix

**Genuinely New (6):**
- Amber Pone (#1986) — LICSW, 2 Endorsed, depression/anxiety/infertility
- Stacy Rankin Greco (#1987) — MSW, LICSW, psychodynamic approach
- Lauren Freisinger (#1988) — RARE dual-credential: 12yr PICU RN + MFT
- Sonya Wallestad (#1989) — Pre-licensed MA, trauma/chronic illness
- Melissa Davenport-LaPlante (#1990) — LMFT, integrative couples therapy
- Tanya Louise Brown / Vibrant Life Therapy (#1991) — GROUP PRACTICE OWNER

**#182 Data-Loss Recoveries (2):**
- Dr. Sonal Markanda (#1992) — originally #1554 (Cycle #150), PhD/HSP psychologist
- Zeba Ahmed (#1993) — originally #1540 (Cycle #149), triple MA+LADC+PreLPCC

## Notable Highlights

- **Lauren Freisinger** is the first RN+MFT dual-credential in the pipeline — 12 years PICU nursing before therapy career. Dual-regulated documentation streams (medical + psychotherapy).
- **Zeba Ahmed** carries 42 CFR Part 2 federal SUD confidentiality on top of HIPAA via LADC credential — among the most complex regulatory profiles in the pipeline.
- **Tanya Louise Brown** is a group practice owner (Vibrant Life Therapy) with multi-provider data exposure.
- Both #182 recoveries were originally deployed from the pre-restructuring 34-page directory — page 21 of the restructured directory served them back.

## Insertion Pitfall (Recurring from #178)

The Python insertion script initially dropped old cycle summaries (file shrank from 1665→1544 lines). Root cause: `new_lines = lines[:insertion_point] + new_leads + [cycle_summary]` discards `lines[insertion_point:]` — all old cycle summaries. **FIX:** `new_lines = lines[:insertion_point] + new_leads + ["\n"] + lines[insertion_point:] + ["\n"] + [cycle_summary]`. Always verify with `wc -l` after insertion — file should GROW by (lead entries + summary lines), never shrink.

## Verification Checklist (Passed)

- 6-pipe count: 435 ✓ (was 427)
- 7-pipe count: 0 ✓
- Old cycle summaries preserved (#193, #194) ✓
- Header updated to Cycle #195 ✓
- Generator line at end of file ✓
- First entry number unchanged ✓
