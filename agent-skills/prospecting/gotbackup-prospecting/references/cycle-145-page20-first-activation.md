# Cycle #145 — Page 19 Completion + Page 20 First Activation (2026-08-07)

**Deployment:** 10 leads (#1496-#1505) — 5 page 19 held reserves + 5 page 20 fresh. No new scrape needed for page 19 portion.

## Source

- **5 held from Cycle #144 page 19 pool** (Emily Weidenbacher, Jackie Wright/META Clinic, Taunya Nelson, Nathan Ross, Megan Lahti) — all confirmed fresh via batch grep (count=2 each from held-list mentions only)
- **5 fresh from Psychology Today page 20** — scraped live in Cycle #145

## Page 20 Structure

20 listing cards: 11 above carousel + 9 below carousel. Same two-group pattern confirmed since page 6.

### Above-Carousel (11 cards)
| Name | Credentials | Location | Phone | Status |
|------|-------------|----------|-------|--------|
| Eddie Luker | LPCC, MA, 1 Endorsed | Serves Area | (608) 802-8582 | Held for #146 |
| Martha Lind | LMFT, MA, 6 Endorsed | Serves Area | (952) 529-4065 | **Deployed #1501** |
| Susan Broadwell (Mind-Body Coaching) | Verified, 1 Endorsed | Serves Area | (952) 800-3137 | Held for #146 |
| Elizabeth Volkman | LPCC, MA, LADC, 1 Endorsed | Online Only | (612) 441-2828 | **Deployed #1505** |
| Heather Barrett | Pre-Licensed, MA, LADC, 1 Endorsed | Serves Area | (952) 395-4168 | Held for #146 |
| Heather Himler (HMG Therapy, LLC) | LPCC, MS | Serves Area | (952) 900-4129 | Held for #146 |
| Mi Ki Leong | LMFT, MS | Online Only | (612) 503-5852 | Held for #146 |
| Patricia Stankovitch | PsyD, LP | Serves Area | (952) 295-4358 | Held for #146 |
| Maisa Boyte | LICSW, MSW, 1 Endorsed | Serves Area | NO PHONE | Held for #146 |
| Valerie J Presa | LMFT, MS, SEP, 2 Endorsed | Serves Area | NO PHONE | Held for #146 |
| Angela Brodine | LPCC, MS, 2 Endorsed | Serves Area | (952) 641-7003 | Held for #146 |

### Below-Carousel (9 cards)
| Name | Credentials | Location | Phone | Status |
|------|-------------|----------|-------|--------|
| Jeff Shively | LICSW, MSW, 1 Endorsed | Online Only | (612) 723-0408 | Held for #146 |
| Nakita T Savant | EdD, MS, BS, CTC, Verified, 1 Endorsed | Serves Area | (952) 260-3077 | Held for #146 |
| Dr. Rebecca Lindstadt | PhD, LCSW, CCM | Online Only | (407) 476-5905 | **Deployed #1504** |
| Ellen Richmond | LPCC | Online Only | (952) 260-4876 | Held for #146 |
| John L Jankord | LMFT, LADC, LPCC, 5 Endorsed | Serves Area | (952) 856-3072 | **Deployed #1502** |
| Suzanne M Johnson | LMFT, MA | Serves Area | (612) 205-7989 | Held for #146 |
| Rosmarie Dauth | LICSW, MSW, LADC | Serves Area | (763) 343-7851 | **Deployed #1503** |
| David Farley | LICSW | Serves Area | (612) 662-7327 | Held for #146 |
| Amy Engelhard | LMFT, MA, 4 Endorsed | Serves Area | (612) 424-3970 | **DUPLICATE** — already #1485 (Cycle #143 page 19) |

## Top 10 Deployed

| # | Name | Credentials | Location | Phone | Key Differentiator |
|---|------|-------------|----------|-------|-------------------|
| 1496 | Emily Weidenbacher | LPCC, 1 Endorsed | Serves Area | (952) 592-4948 | Teens/college/young adults, ADHD/neurodiversity, Fall openings |
| 1497 | Jackie Wright / META Clinic, LLC | Verified, 1 Endorsed | Online Only | NO PHONE | GROUP PRACTICE, evidence-based assessment model |
| 1498 | Taunya Nelson | Pre-Licensed, MA, PhD | Serves Area | (952) 395-6723 | PhD-level pre-licensed — rarest credential path, grief specialist |
| 1499 | Nathan Ross | Pre-Licensed, MA | Serves Area | (612) 482-6241 | First responder + men's mental health, ADHD/neurodivergent |
| 1500 | Megan Lahti | MA, LPCC | Serves Area | (952) 479-5940 | Anxiety + life transitions + relationships |
| 1501 | Martha Lind | MA, LMFT | Serves Area | (952) 529-4065 | 6 ENDORSED, EMDR + somatic + parts-work |
| 1502 | John L Jankord | LMFT, LADC, LPCC | Serves Area | (952) 856-3072 | TRIPLE LICENSE, 5 Endorsed, 26+ years |
| 1503 | Rosmarie Dauth | MSW, LICSW, LADC | Serves Area | (763) 343-7851 | Dual LICSW+LADC, philosophical depth approach |
| 1504 | Dr. Rebecca Lindstadt | PhD, LCSW, CCM | Online Only | (407) 476-5905 | PhD + CCM, 22 years, multi-provider, NOT ACCEPTING |
| 1505 | Elizabeth Volkman | MA, LPCC, LADC | Online Only | (612) 441-2828 | Dual LPCC+LADC, personality disorders + PTSD specialist |

## Cross-Page Duplicate

**Amy Engelhard** — deployed as #1485 from page 19 (Cycle #143). Reappeared on page 20 below-carousel group during Cycle #145 scrape. Caught by batch grep: `grep -ci "Amy Engelhard"` returned count=2 (deployment entry + Cycle #143 summary mention). This is the same pattern as Johnathan Elliott in Cycle #143 — a deployed therapist from an earlier page shifting to a later page via Psychology Today rotation. The batch grep caught it automatically.

## Phone Extraction

18 phones extracted from 20 cards via `browser_console`:
```js
Array.from(document.querySelectorAll('a[href^="tel:"]')).map(a => a.textContent.trim()).join('\n')
```
2 no-phone: Maisa Boyte, Valerie J Presa. Both had Email buttons but no tel: links.

## Insertion Method

Python script via `write_file("/tmp/gb_cycle145.py")` + `terminal("python3 /tmp/gb_cycle145.py")`. Found insertion point by locating "Generated by Altair" line containing "#144". Post-insertion patch to fix the old cycle summary line and header count.

## Stats

- **Cycle:** #145
- **Deployed:** 10 (#1496-#1505)
- **Source:** 5 page 19 held + 5 page 20 fresh
- **Total recovered:** 189 (across #127-#145)
- **Page 19:** 100% COMPLETE (20/20 across #143-145)
- **Page 20:** 25% deployed (5/20), 14 held, 1 duplicate
- **Pagination:** 24 pages confirmed (EXPANDED from 23)
- **Credential distribution:** 3 LPCCs, 2 LMFTs, 2 Pre-Licensed, 1 LICSW, 1 Group Practice, 1 LCSW
- **New credential types:** CCM (Certified Case Manager), first triple license (LMFT+LADC+LPCC), first PhD pre-licensed
- **No-phone:** 1 (Jackie Wright/META Clinic)
- **Cross-page duplicates:** 1 (Amy Engelhard)

## Strategy for #146

1. PRIMARY: Deploy from page 20 held pool (14 names) + begin page 21 first activation
2. SECONDARY: Continue page 20 completion for any remaining fresh names after page rotation
3. TARGET: 199+ recovered leads by Cycle #147
