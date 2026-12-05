# Ideal Client Profile Configuration

**Last Updated:** 2026-09-07
**Source:** Brian's AI Services targeting preferences

## Target Company Profile

### Firmographics

| Dimension | Target Range | Weight in Target Fit | Rationale |
|-----------|--------------|---------------------|-----------|
| **Employees** | 50-200 | 40% | Large enough to have budget & implementation capacity; small enough to be agile and need external help |
| **Revenue (ARR)** | $1M - $10M | 30% | Indicates product-market fit and budget for AI projects ($50k-$500k range) |
| **Funding Stage** | Seed, Series A | 30% | Post-revenue, pre-scale; actively building team and infrastructure |

### Scoring Functions

#### Employee Count Fit (0-1)
```
if employees < 25:          0.0 (sharp cutoff - too small)
elif employees < 50:        (employees - 25) / 25  (linear ramp 0→1)
elif employees <= 200:      1.0 (sweet spot)
elif employees <= 500:      max(0, 1 - (employees - 200) / 300) (linear falloff)
else:                       0.0
```

#### Revenue Fit (0-1)
```
if revenue < $1M:           revenue / $1M (linear ramp 0→1)
elif revenue <= $10M:       1.0 (sweet spot)
elif revenue <= $30M:       max(0, 1 - (revenue - $10M) / $20M) (linear falloff)
else:                       0.0
```

#### Funding Stage Fit (0-1)
```
Seed / Series A:            1.0
Pre-Seed / Series B:        0.5
Series C+ / Public / Other: 0.0
```

### Target Fit Score
```
target_fit = 0.4 × employee_fit + 0.3 × revenue_fit + 0.3 × funding_fit
```

---

## Location Preferences

### Tier 1: Exact Metro Match (Location Fit = 1.0)
| Metro | State(s) | Notes |
|-------|----------|-------|
| Twin Cities | MN, WI | Primary market - Brian's home base |
| Las Vegas | NV | Strong target |
| Orlando | FL | Strong target |
| Dallas | TX | Strong target |
| Oklahoma City | OK | Strong target |

### Tier 2: State Match (Location Fit = 0.5)
| State | Notes |
|-------|-------|
| MN, WI | Twin Cities metro area |
| NV | Las Vegas metro |
| FL | Orlando metro |
| TX | Dallas metro |
| OK | OKC metro |

### Tier 3: All Other (Location Fit = 0.0)
- Still logged and scored on AI-need + target-fit
- Lower priority for outreach

---

## AI-Need Scoring (Discovery Phase)

### Signal Weights (sum = 10 points max)
| Signal | Weight | Description |
|--------|--------|-------------|
| Admin/Sales Job Ratio | 6.0 | High ratio = many automatable roles |
| AI Keyword Ratio | 4.0 | Already investing in AI talent |
| Growth Stagnation | 1.0 | Flat/no growth signals need for efficiency |
| Recent Changes | 1.0 | Layoffs, leadership changes, pivots |
| News Volume Uptick | 1.0 | Increased market attention |
| Tech Gap (no AI tools) | 1.0 | Gap between need and capability |
| Sentiment Pain | 1.0 | "manual", "slow", "error" mentions |

### AI-Need Score Formula
```
ai_need_score = min(10, admin_ratio × 6 + ai_ratio × 4)
```

### Signal Thresholds for Outreach Priority
| Score Range | Priority | Action |
|-------------|----------|--------|
| 7.0 - 10.0 | HIGH | Immediate outreach with custom pitch |
| 5.0 - 6.9 | MEDIUM | Add to nurture sequence |
| 3.0 - 4.9 | LOW | Monitor for signal changes |
| 0.0 - 2.9 | NONE | Archive / deprioritize |

---

## Combined Scoring (Final Ranking)

```
combined_score = 0.5 × (ai_need_score / 10) + 0.3 × target_fit_score + 0.2 × location_fit_score
```

### Priority Tiers

| Combined Score | Tier | Outreach Strategy |
|----------------|------|-------------------|
| ≥ 0.6 | TIER 1 - Hot | Direct outreach, custom audit, schedule call |
| 0.4 - 0.59 | TIER 2 - Warm | Signal-based email, offer free audit |
| 0.2 - 0.39 | TIER 3 - Cold | Add to newsletter, retarget |
| < 0.2 | TIER 4 - Archive | Keep in DB, no active outreach |

---

## Pitch Template Selection (Auto)

Based on dominant AI-need signal:

| Dominant Signal | Template | Focus |
|-----------------|----------|-------|
| High admin_ratio | `admin_overload.md` | Task automation, RAG for SOPs, ticket deflection |
| High ai_ratio + tech_gap | `tech_gap.md` | Custom LLM/RAG integration, replacing brittle scripts |
| High growth_flat + recent_change | `growth_stall.md` | Predictive analytics, lead scoring, churn reduction |

---

## Configuration Notes

### Adjustable Parameters (edit in enrichment script)
- Employee band: 50-200 (ramp 25-50)
- Revenue band: $1M-$10M
- Preferred metros: `Twin Cities Las Vegas Orlando Dallas OKC`
- Preferred states: `MN WI NV FL TX OK`
- Scoring weights: 0.5/0.3/0.2 (ai_need/target/location)

### Future Enhancements
1. Add industry vertical filter (SaaS, MLM, Real Estate, Local Services)
2. Incorporate technographic data (BuiltWith, HG Insights)
3. Add intent signals (G2 reviews, tech stack changes)
4. Implement dynamic weight adjustment based on reply rates