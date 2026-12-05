# Cycle #144 — Page 19 Held Reserve Deployment (2026-08-07)

**Deployment:** 10 leads (#1486-#1495) — all from the 15 page 19 held pool identified in Cycle #143. No new scrape needed.

## Source

All 10 deployed from the Cycle #143 page 19 held pool. The 15 names were batch-grep cross-referenced — all confirmed fresh (13 with count=1 from held-section mention only; 3 with count=2 from held-section + stats mention: Amber Boesel, Susan E Boyer, Zoe C Johnson). No Johnathan Elliott-style duplicate caught — the #143 lesson held.

## Top 10 Deployed (Prioritized by Credential Strength)

| # | Name | Credentials | Location | Phone | Key Differentiator |
|---|------|-------------|----------|-------|-------------------|
| 1486 | Dr. Sandra Streitman | PhD, LP | Serves Area | (952) 856-7394 | 40+ YEARS — school + clinical + neuropsychology, comprehensive testing |
| 1487 | Susan E Boyer | MA, LMFT, CEAP | Serves Area | (952) 373-0498 | FIRST CEAP in pipeline — workplace + clinical dual documentation |
| 1488 | Dr. Thomas T Nguyen | PsyD, LP | Online Only | (651) 432-0400 | PSYPACT 42-state telehealth, dual MN+GA license, WAITLIST |
| 1489 | Dr. Anna L Tierney | PhD, LP | Serves Area | (763) 280-8449 | 2 Endorsed, full caseload, eating disorders + OCD specialist |
| 1490 | Claire DeBenedetto | MS, LMFT | Serves Area | (952) 260-5230 | 4 Endorsed, former gymnast, student-athlete EMDR specialist |
| 1491 | Jamie Larson Jones | MS, LPCC | Serves Area | (612) 294-8202 | 4 Endorsed, relationship-focused depth therapist |
| 1492 | Amber Boesel | MA, LPC, ATR | Serves Area | (763) 363-5078 | Registered Art Therapist, eco-therapy + neurological art-making |
| 1493 | Zoe C Johnson | LPCC, ATR, MBPT | Serves Area | (952) 260-4667 | Triple credential, psychedelic integration, body-mind-spirit-creativity |
| 1494 | Tara Herrmann | MSW, LICSW, LADC | Online Only | (612) 887-3644 | Dual LICSW+LADC license + EMDR, addiction dual specialist |
| 1495 | Elliot Shively | MSW, LGSW | Serves Area | (952) 522-3537 | 3 Endorsed, women's developmental specialist, same-week openings |

## 5 Held for Cycle #145

| Name | Credentials | Location | Phone | Highlights |
|------|-------------|----------|-------|------------|
| Emily Weidenbacher | LPCC, 1 Endorsed | Serves Area | (952) 592-4948 | Teens + college + young adults, ADHD/neurodiversity, Fall openings |
| Jackie Wright — META Clinic, LLC | Verified, 1 Endorsed | Online Only | NO PHONE | Group practice, evidence-based care, comprehensive assessment model |
| Taunya Nelson | Pre-Licensed, MA, PhD | Serves Area | (952) 395-6723 | PhD-level pre-licensed, grief + life changes + relationships |
| Nathan Ross | Pre-Licensed, MA | Serves Area | (612) 482-6241 | First responder specialist, men's mental health, ADHD + neurodivergent affirming |
| Megan Lahti | MA, LPCC | Serves Area | (952) 479-5940 | Anxiety + life transitions + relationships + communication skills |

## Insertion Method

Python script via `write_file` + `terminal("python3 /tmp/gb_cycle144.py")` — found insertion point by locating `#1485` entry line via `content.find()`, inserted 10 entries after its newline, replaced held section from "15 Fresh" to "5 Remaining for #145", updated header counts and strategy.

No `|` separator needed — file is in recovery mode. Insertion after last deployed entry (#1485) worked cleanly.

## Stats

- **Cycle:** #144
- **Deployed:** 10 (#1486-#1495)
- **Source:** 10 from 15 page 19 held (Cycle #143)
- **Total recovered:** 179 (across #127-#144)
- **Page 19:** 75% deployed (15/20 — 5 in #143 + 10 in #144)
- **Held for #145:** 5
- **Pagination:** 23 pages confirmed
- **Credential distribution:** 3 PhD/PsyD Psychologists (30%), 2 LICSWs, 1 LMFT+CEAP, 1 LMFT, 1 LPCC, 1 LPC+ATR, 1 LPCC+ATR+MBPT, 1 LGSW
- **New credential types deployed:** CEAP (pipeline first), PSYPACT, MBPT
- **Waitlist/Full:** 2 (Nguyen, Tierney)
- **No-phone:** 0
- **Cross-page duplicates:** 0 (all 15 confirmed fresh via batch grep)

## Strategy for #145

1. PRIMARY: Deploy remaining 5 page 19 held + begin page 20 first activation
2. Page 20 offers ~20 fresh cards
3. TARGET: 189+ recovered leads by Cycle #146
