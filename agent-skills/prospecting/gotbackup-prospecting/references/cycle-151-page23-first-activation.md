# Cycle #151 — Psychology Today Page 23 First Activation

**Date:** 2026-08-07
**Cycle:** #151
**Deployed:** 10 (#1556-#1565)
**Source:** Psychology Today Edina page 23 — FIRST ACTIVATION
**Total leads:** 249 (239 prior + 10)

## Deployment

| # | Name | Credentials | Phone | Hook |
|---|------|-------------|-------|------|
| 1556 | Myeida Beasley | LPCC, MA, 1E | (952) 209-9065 | SSP certified, pediatric, trauma-informed, neurodiversity-affirming |
| 1557 | Theresa J Crawford | LMFT, MA, 2E | (612) 223-7495 | Compassionate generalist, Waitlist, telehealth + in person |
| 1558 | Jane Gallagher | LADC, LPCC, MA | (612) 800-8054 | Dual SUD+MH, EMDR, hypnotherapy, 42 CFR Part 2, Waitlist |
| 1559 | Lauryn Nelson | Pre-Licensed, MA, LAMFT | (651) 409-3237 | Narcissistic abuse + high control groups, Online Only |
| 1560 | Anna Krull (Portage Psychology) | PsyD, LP, LPCC, LMFT, 1E | (612) 662-7861 | FOUR credentials, ADHD/Autism/LD assessments |
| 1561 | Chad Bolstrom | LPCC, MA | (612) 223-7460 | Mind-body experiential therapist |
| 1562 | Anne Bauers | LMFT, MA, 5E | (612) 351-0120 | Sexual issues + couples, 5 Endorsed |
| 1563 | Jade B. Rafferty | PhD, LP | (612) 431-8509 | Pediatric medical/neurological — FND, EDS, POTS, oncology |
| 1564 | Marsha Molinari | Clinical Social Work/Therapist | (952) 314-3943 | Triple background: nursing + psych + social work, no photo |
| 1565 | Corey Busch | LMFT, MA, 1E | (612) 351-6174 | IFS (Internal Family Systems) specialist |

## Page 23 Structure

- **Total cards:** 21 (11 above carousel + 10 below carousel) — consistent with pages 6-22
- **Previously deployed caught:** 2 (Daniel Conybeare #1510 ABPP from Cycle #146, Lily Vernier #1549 from Cycle #150)
- **Cross-page duplicates caught:** 2 (Patricia Stankovitch #1519 from page 20, Layla Abdi #1547 from page 22)
- **Carousel-only (no profile data):** Derek Johnson-Dean, Grace Nelson
- **No phone:** 2 (Daniel Conybeare, Bee Thomas)

## Held Reserves for #152

| Name | Credentials | Phone | Notes |
|------|-------------|-------|-------|
| Bee Thomas | LICSW, MSW, 1E | NO PHONE | Queer/non-binary/neurodivergent, complex trauma, NOT ACCEPTING |
| Susie Cadena Wold | Pre-Licensed, MA, 2E | (612) 887-1756 | Collaborative non-judgmental, Online Only |
| Mirtha Solis | Verified, MSW, NLP, CH, 1E | (612) 255-6948 | Life coach, NLP, hypnosis, energy work |
| Nakita T Savant | Verified, EdD, MS, BS, CTC, 1E | (952) 260-3077 | Transformation life coaching |
| Ben Hoogland | LMFT, MS, 2E | (952) 209-7180 | Infidelity/couples, sexual dissatisfaction |
| Katie Sabe | Pre-Licensed, MA | (612) 662-5816 | Person-centered, grounding, Online Only |
| Daniel Conybeare | PhD, ABPP | NO PHONE | ALREADY DEPLOYED #1510, reappeared — DO NOT REDEPLOY |

## New Discoveries

- **Pagination EXPANDED from 26 to 27** — Psychology Today added one page
- **SSP credential** — Safe and Sound Protocol, auditory intervention (Myeida Beasley #1556)
- **LAMFT credential** — Licensed Associate Marriage and Family Therapist, pre-independent licensure (Lauryn Nelson #1559)
- **Quad-credential psychologist** — PsyD + LP + LPCC + LMFT, first four-credential therapist (Anna Krull #1560)
- **FND/EDS/POTS subspecialty** — pediatric medical-neurological psychology (Jade Rafferty #1563)
- **Triple-background therapist** — nursing + psychology + social work (Marsha Molinari #1564)

## Pitfall: 7-Pipe Format in Insertion Script

The `write_file` template for insertion used `|||||||` (7 pipes) instead of `||||||` (6 pipes). This was discovered when `grep "^|||||| "` still matched the lines (substring match). The fix script removed misplaced Cycle #150 entries below the separator and appended a clean Cycle #151 summary. Key lesson: **count the pipes in the template string carefully** — `grep -c "^|||||| "` will match both 6-pipe and 7-pipe formats because `|||||| ` is a substring of `||||||| `. After insertion, always run `grep -c "^||||||| "` to detect accidental 7-pipe entries.

## Pagination Update

Psychology Today Edina directory now shows pages 1-27 (up from 26). Pages 24-27 remain completely untapped (~80+ cards). Page 23 is the newest frontier reached.

## Cross-Page Migration Confirmed

Patricia Stankovitch (deployed #1519 from page 20 held reserves, Cycle #147) and Layla Abdi (deployed #1547 from page 22 held + page 21 live, Cycle #150) both reappeared on page 23. Daniel Conybeare (#1510, Cycle #146) also reappeared. This further confirms the established page-to-page rotation pattern — deployed therapists circulate through later pages.
