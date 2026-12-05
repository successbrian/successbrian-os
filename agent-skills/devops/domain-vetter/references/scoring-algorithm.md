# Domain Scoring Algorithm

## Weighted Composite Formula

```
Weighted Score = SEO_Composite × 0.35 + Brand_Composite × 0.25 + Monetization × 0.25 + Content_Fit × 0.15
```

All sub-scores are on a 0–10 scale. The final weighted score is 0–10.

---

## 1. SEO Composite (35% of total)

### Search Volume Score (50% of SEO)
Log-scale normalization of monthly search volume:

| Volume | Score | Description |
|--------|-------|-------------|
| 0 (unknown) | 1 | Worst — no data |
| 10 | 2 | Very niche |
| 100 | 4 | Small niche |
| 1,000 | 6 | Decent |
| 10,000 | 8 | Strong |
| 100,000+ | 10 | Massive |

Formula: `min(10, max(1, log10(sv) * 2))`

### Competition Score (30% of SEO)
Lower competition = higher score. The `competition_level` field is 1–10 (1 = low competition, best for us).

Formula: `max(1, 11 - competition_level)`

### CPC Signal (20% of SEO)
Higher CPC = more advertiser demand = more monetizable:

| CPC Range | Score |
|-----------|-------|
| > $5.00 | 10 |
| $1.00–$5.00 | 7 |
| $0.01–$0.99 | 4 |
| $0.00 | 2 |

---

## 2. Brand Composite (25% of total)

### Brandability (40% of brand)
User-assigned 1–10 score. Default 5 if unset.

### Length Score (30% of brand)
Short domains are more memorable:

| Characters | Score |
|-----------|-------|
| ≤ 6 | 10 |
| 7–10 | 8 |
| 11–14 | 5 |
| 15–18 | 3 |
| 19+ | 1 |

Only counts the name part (before the dot).

### Memorability (20% of brand)
Starts at 10, then penalties:
- Hyphens: -3
- Contains digits: -2
- Consonant clusters of 4+: -1 each
- No vowels at all: floor to 3
- Has vowels AND ≤ 12 chars: +1 bonus

Floor: 1, Ceiling: 10.

### TLD Bonus (10% of brand)
| TLD | Bonus |
|-----|-------|
| .com | 1.5 |
| .io | 0.9 |
| .org | 0.8 |
| .net | 0.6 |
| .co | 0.5 |
| .blog | 0.3 |
| .info | 0.1 |
| .xyz | 0.0 |

---

## 3. Monetization Score (25% of total)

User-assigned 1–10 score. During quick-scoring (no user input), estimated from niche:

### High-Value Niches (auto-score: 8)
finance, insurance, legal, real estate, crypto, saas, health, loans

### Medium-Value Niches (auto-score: 6)
fitness, food, travel, education, tech, parenting, diy

### Everything Else (auto-score: 5)

These auto-scores are overridden once the user provides an explicit `monetization_score`.

---

## 4. Content Fit Score (15% of total)

User-assigned 1–10 score. How naturally does this domain lend itself to blog content? A domain like "fridleyrealestate.com" has natural content angles (market reports, home buying guides, neighborhood profiles). A domain like "xyztools99.com" doesn't.

Default 5 if unset.

---

## Quick-Score Tiers

When no SEO data exists yet, the quick-score combines:
- Brand composite (from domain name analysis)
- Estimated monetization (from niche)
- Default SEO (2.7 — worst case)
- Default content fit (5)

| Quick Score | Tier | Action |
|-------------|------|--------|
| 7.5+ | ⭐ STRONG | Fast-track — great domain even without SEO data |
| 5.5–7.4 | ✦ WORTH RESEARCHING | Needs real SEO data — could jump to 7+ |
| 3.5–5.4 | · BORDERLINE | Unlikely to break 7 even with good SEO data |
| Below 3.5 | ❄ WEAK | Probably skip |

A domain with SEO data typically gains 1.5–2.5 points over its quick-score. A "worth researching" domain at 5.6 could hit 7.6+ once search volume and low competition are confirmed.
