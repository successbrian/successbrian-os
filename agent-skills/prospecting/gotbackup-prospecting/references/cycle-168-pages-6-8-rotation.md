# Cycle #168 — Pages 6-8 Rotation Harvest (2026-08-08)

**Deployment:** 10 leads (#1724-#1733) — 8 completely fresh + 2 from summary/held-only mentions (never actually deployed before).

## Pages 6-8 Rotation Harvest

Pages 6-8, last scraped ~40 cycles ago. 39 candidates scraped. 20 fresh (51% rotation rate), 19 already deployed.

| Page | Cards | Fresh | Rotation % |
|------|-------|-------|------------|
| Page 6 | 18 | 6 | 33% |
| Page 7 | 13 | 8 | 62% |
| Page 8 | 8 | 6 | 75% |
| **Combined** | **39** | **20** | **51%** |

Rotation rate HIGHER than pages 3-5 (40%) and comparable to pages 1-2 (56%). Early-page rotation remains the most productive pipeline strategy.

## Cross-Reference Pitfall: Summary Mentions vs Deployments

12 candidates showed count=1 or 2 from `grep -c "Name"` but the hits were ONLY in cycle summary text and held lists — NOT actual deployments. The distinction:

```bash
# WRONG — catches summary mentions:
grep -c "Name" leads-found.md

# RIGHT — catches only deployed entries:
grep -c "||||||.*\*\*Name\*\*" leads-found.md
```

Names caught by the first but NOT the second: Gretchen S Johnson, Kevin Sperle, Sarah Krohn, Larry Suess, Katherine Jones, Alicia Exsted, Charles Kane, Justina Kopp, Tamara Pribnow, Catherine Porthan, Audrey R Wolfgramm, Jason Tharaldson — all only mentioned in cycle summaries/held lists, never deployed.

This is already documented in the skill's "PITFALL — grep -ci counts cycle summary mentions (Cycle #162)" but worth re-emphasizing: ALWAYS use the deployment-pattern grep for cross-reference, not plain name grep.

## Top Deployments

| # | Name | Key Differentiator |
|---|------|-------------------|
| 1724 | Gretchen S Johnson | FIVE credentials (LPC, MA, LSC, CC), 4 Endorsed — most diversely credentialed |
| 1725 | Jason Tharaldson | 20+ year LMFT, 4 Endorsed, Heart and Soul Counseling branded practice |
| 1726 | Elizabeth Clare Bohun | 30+ year psychodynamic LICSW, 2 Endorsed, Online Only |
| 1727 | Deqo Ahmed | TRILINGUAL (Somali, Swahili, English) LICSW, WAITLIST — first trilingual |
| 1728 | Siobhan Fitzgerald | 1 Endorsed LICSW, uniquely uplifting therapeutic presence |
| 1729 | Kevin Sperle | 2 Endorsed, LGBTQ+ men's + ENM specialist, somatic — first ENM-affirming |
| 1730 | Alicia Exsted | 2 Endorsed LPCC, broad-scope self-discovery focus |
| 1731 | Charles Kane | 2 Endorsed LPCC, LGBTQIA+ young adults specialist |
| 1732 | Justina Kopp | LAMFT, WAITLIST, holistic family systems |
| 1733 | Catherine Porthan | LMFT, lifespan practice, 55424 ZIP expansion |

## Pipeline Firsts This Cycle

- FIRST FIVE-CREDENTIAL counselor: Gretchen S Johnson #1724 (LPC + MA + LSC + CC)
- FIRST TRILINGUAL Somali/Swahili/English therapist: Deqo Ahmed #1727
- FIRST ENM (Ethically Non-Monogamous) affirming specialist deployed: Kevin Sperle #1729
- FIRST Heart and Soul Counseling branded practice: Jason Tharaldson #1725

## Held for #169 (10+)

Michelle Pahl, Jennifer Laska, Brenda Hightshoe, Sarah Krohn, Larry Suess, Katherine Jones, Katey Cole, Brian Apland, Tamara Pribnow, plus pages 6-8 below-carousel not yet fully scraped.

## Early-Page Rotation Progression

| Pages | Rotation Rate | Cycle |
|-------|--------------|-------|
| 1-2 | 56% | #166 |
| 3-5 | 40% | #167 |
| 6-8 | 51% | #168 |

Diminishing rotation is NOT monotonic — pages 6-8 had better rotation than pages 3-5. Page depth alone doesn't predict freshness.

## Stats

- Cycle: #168
- Deployed: 10 (#1724-#1733)
- Total leads: 417 → 427
- Pages scraped: 6-8 (rotation harvest)
- Rotation rate: 51% combined (20/39 fresh)
- 8 completely fresh + 2 from summary-only mentions
- 7-pipe: 0
- 6-pipe entries: 348 → 358

## Strategy for #169

1. PRIMARY: Pages 9-11 rotation harvest (~35 cycles since last scrape)
2. SECONDARY: Deploy from 10+ held fresh (pages 6-8 remaining)
3. TERTIARY: Page 34 re-scrape for rotation candidates
4. TARGET: 437+
