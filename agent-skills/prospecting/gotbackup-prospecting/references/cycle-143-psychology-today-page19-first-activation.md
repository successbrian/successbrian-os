# Cycle #143 — Page 18 Completion + Page 19 First Activation (2026-08-07)

**Deployment:** 10 leads (#1476-#1485) — 5 from page 18 held reserves + 5 fresh from Psychology Today Edina page 19 first activation.

## Page 18 Held Reserves Deployed (5)

These 5 were identified during Cycle #142 page 18 scraping and held for #143:

| # | Name | Credentials | Location | Phone | Niche |
|---|------|-------------|----------|-------|-------|
| 1476 | Laura Balfour — Balfour Therapy | LICSW | Edina 55435 | (612) 255-9037 | Intersectional theorist, mixed-race, eating disorders + chemical dependency + autism in women |
| 1477 | Pam Sutton | Pre-Licensed | Edina 55439 | (952) 529-4403 | Children 8+ to adults, play therapy + creativity, grief/loss specialist |
| 1478 | Lauren Christine Kolsum | LPCC, MA | Online Only | (763) 265-7970 | 1 Endorsed, IFS + EMDR specialist, experiential approach, trauma + relationships |
| 1479 | Amanda Sullivan | LICSW | Serves Area | (651) 615-7206 | EMDR + mindfulness + somatic, adult women specialist, holistic framework |
| 1480 | Kiel Walters | LICSW | Serves Area | (612) 260-1537 | 2 Endorsed, anxiety + depression + trauma, parent guidance + teen specialist |

## Page 19 First Activation — Fresh Scrape (5)

Page 19 was navigated via `browser_navigate("https://www.psychologytoday.com/us/therapists/mn/edina?page=19")`. **All 20 listing cards were 100% fresh — zero cross-page duplicates.** This is the first completely untapped page since the early Psychology Today cycles.

### Page 19 Structure

20 listing cards: 11 above carousel + 9 below carousel (standard two-group structure since page 6).

19 of 20 had phone numbers (META Clinic was the only no-phone). Phones extracted via `browser_console`:
```js
Array.from(document.querySelectorAll('a[href^="tel:"]')).map(a => a.textContent.trim()).join('\n')
```

### Page 19 Pagination

Navigation bar at bottom shows pages 1-23 — **expanded from 22** in Cycle #142. Psychology Today continues actively adding therapists to the Edina directory.

### Top 5 Deployed from Page 19

| # | Name | Credentials | Location | Phone | Niche |
|---|------|-------------|----------|-------|-------|
| 1481 | Macey Christian | LICSW, PMH-C | Serves Area | (651) 409-9034 | **7 ENDORSED — PIPELINE RECORD** (beats Jac Stringer's 4). Perinatal Mental Health Certified (PMH-C). ART Master Certified. Women + birthing parents specialist |
| 1482 | Mari Tankenoff | PhD, LP, CC, LPCC | Online Only | (612) 260-5169 | **6 credentials (MA+LP+PhD+CC+LPCC)** — most credentialed single provider. 30+ YEARS in practice. Individuals + couples + groups + organizations |
| 1483 | Morgen Simpson | MSW, LICSW, TTP, DARTT, EMDR | Serves Area | (952) 900-7841 | 5 credentials (MSW+LICSW+TTP+DARTT+EMDR). Complex childhood developmental/relational trauma. Long-term relational therapy "months to years" |
| 1484 | Eric Peterson | LPCC, MA, LADC | Serves Area | (763) 225-1349 | **First KAP provider in pipeline** — Ketamine-Assisted Psychotherapy. Dual LPCC+LADC. ACT+CBT+transpersonal+somatic synthesis |
| 1485 | Amy Engelhard | MA, LMFT | Serves Area | (612) 424-3970 | 4 Endorsed. Parenting specialist. Authentic profile voice ("Parenting is HARD"). Family systems multi-member documentation |

### 15 Held for Cycle #144

These 15 therapists from page 19 were cross-referenced and confirmed fresh (0 hits each) — held for future cycles:

- **Emily Weidenbacher** — LPCC, 1 Endorsed, Serves Area, (952) 592-4948. Teens + college + young adults, ADHD/neurodiversity, current Fall openings.
- **Jackie Wright — META Clinic, LLC** — Verified, 1 Endorsed, Online Only, NO PHONE. Group practice, evidence-based care, comprehensive assessment model.
- **Amber Boesel** — MA, LPC, ATR, Serves Area, (763) 363-5078. Registered Art Therapist (ATR), neurological-informed art-making, nature-based eco-therapy, identity + trauma.
- **Elliot Shively** — MSW, LGSW, 3 Endorsed, Serves Area, (952) 522-3537. Women specialist (adults/young adults/teens), relationship + anxiety + depression + childhood trauma, same-week openings.
- **Taunya Nelson** — Pre-Licensed, MA, PhD, Serves Area, (952) 395-6723. PhD-level pre-licensed, grief + life changes + relationships.
- **Susan E Boyer** — LMFT, CEAP, Serves Area, (952) 373-0498. **First CEAP credential in pipeline** — Certified Employee Assistance Professional. Workplace + personal life integration.
- **Sandra Streitman** — PhD, LP, Serves Area, (952) 856-7394. **40+ YEARS** clinical experience, school + clinical + neuropsychology, comprehensive neuropsychological testing.
- **Claire DeBenedetto** — MS, LMFT, 4 Endorsed, Serves Area, (952) 260-5230. Former gymnast, student-athlete mental performance specialist, EMDR for performance blocks.
- **Tara Herrmann** — MSW, LICSW, LADC, Online Only, (612) 887-3644. Dual LICSW+LADC, addiction + EMDR dual specialist.
- **Nathan Ross** — Pre-Licensed, MA, Serves Area, (612) 482-6241. First responder specialist, men's mental health, ADHD + neurodivergent affirming.
- **Megan Lahti** — MA, LPCC, Serves Area, (952) 479-5940. Anxiety + life transitions + relationships + communication skills.
- **Anna L Tierney** — PhD, LP, 2 Endorsed, Serves Area, (763) 280-8449. NOT ACCEPTING NEW CLIENTS. Anxiety + OCD + perfectionism + eating disorders.
- **Dr. Thomas T Nguyen** — PsyD, LP, Online Only, (651) 432-0400. WAITLIST. PSYPACT (42-state telehealth), licensed MN + GA.
- **Jamie Larson Jones** — MS, LPCC, 4 Endorsed, Serves Area, (612) 294-8202. Relationship-focused depth therapy.
- **Zoe C Johnson** — LPCC, ATR, MBPT, Serves Area, (952) 260-4667. Art Therapist (ATR) + Mind-Body Practitioner (MBPT), women's trauma-informed, psychedelic integration.

## Notable Discoveries

### Pipeline Record: 7 Endorsed
Macey Christian (#1481) with 7 Endorsed smashes the previous record of 4 (Jac Stringer #1470, Amy Engelhard #1485). This reflects deep professional respect and referral network density.

### New Credential Types (5)
- **PMH-C** — Perinatal Mental Health Certified (Macey Christian #1481)
- **TTP** — Trauma Therapy Professional (Morgen Simpson #1483)
- **DARTT** — Developmental and Relational Trauma Therapy (Morgen Simpson #1483)
- **KAP** — Ketamine-Assisted Psychotherapy provider (Eric Peterson #1484)
- **CEAP** — Certified Employee Assistance Professional (Susan E Boyer, in held pool)

### 6-Credential Psychologist
Mari Tankenoff (#1482): MA + LP + PhD + CC (Certified Coach) + LPCC. Most credentialed single provider discovered. 30+ years spanning individuals, couples, groups, AND organizations.

### First KAP Provider
Eric Peterson (#1484) offers Ketamine-Assisted Psychotherapy — one of the most documentation-intensive modalities. KAP generates medical screening, preparation, dosing, integration, and safety monitoring records per client.

## Filtered: Johnathan Elliott — Duplicate Caught

Johnathan Elliott appeared on the Cycle #142 page 18 held list for #143 but was ALREADY DEPLOYED as #1444 in Cycle #139 (page 16 first activation). The cross-reference grep caught count=5 hits. **Lesson: batch-grep held leads just like fresh scrapes.** A "held" designation from a prior cycle does not guarantee freshness — Psychology Today rotation can place the same therapist on multiple pages across cycles.

## Insertion Pattern (Recovery Mode)

The leads file is in recovery mode (no `|` separator). Insertion used reverse iteration to find the last deployed entry:
```python
for i in range(len(lines) - 1, -1, -1):
    if lines[i].strip().startswith("| 1475 |"):
        insert_idx = i + 1
        break
```
Then removed the old "Page 18 Held for Cycle #143" section and replaced with the new deployment table + new held section + new cycle stats. Header updated to Cycle #143, 169 leads.

## Stats

- **Cycle:** #143
- **Deployed:** 10 (#1476-#1485)
- **Source:** 5 page 18 held + 5 page 19 fresh
- **Total recovered:** 169 (across #127-#143)
- **Page 18:** COMPLETE (13/13 fresh across #142-143)
- **Page 19:** 25% deployed (5/20), 0 cross-page duplicates
- **Held for #144:** 15 from page 19
- **Pagination:** 23 pages confirmed (expanded from 22)
- **Pipeline records set:** 7-Endorsed (Macey Christian), 6-credential provider (Mari Tankenoff)
- **New credential types:** PMH-C, TTP, DARTT, KAP, CEAP
- **Johnathan Elliott:** Duplicate caught — already #1444 from Cycle #139
