# TrafficStreemz Scoring Model

## Composite Score Formula

```
composite_score = 
  (oliabo_score      * 1.0) +
  (gotbackup_score   * 0.8) +
  (systems_score     * 0.7) +
  (crypto_score      * 0.6) +
  (mlm_score         * 0.9)
```

## Interest Scores (0-100 each)

### Oliabo Score
| Signal | Points |
|--------|--------|
| In `oliabo` pipeline | +50 |
| In `lead_scraper.oliabo_leads` | +100 |
| `mlm_signals` includes Oliabo | +20 |
| Has phone | +5 |
| Has email | +5 |

### GotBackup Score
| Signal | Points |
|--------|--------|
| In `got_backup` pipeline | +50 |
| In `oliabo` pipeline | +10 |
| In `lead_scraper.oliabo_leads` | +30 |
| Has phone | +5 |
| Has email | +5 |

### Systems/Leads Score
| Signal | Points |
|--------|--------|
| In `got_traffic` pipeline | +40 |
| In `real_estate` pipeline | +40 |
| In `got_backup` pipeline | +20 |
| In `oliabo` pipeline | +5 |
| Has phone | +5 |

### Crypto/Forex Score
| Signal | Points |
|--------|--------|
| In `crypto_forex` pipeline | +50 |
| In `crypto_intelligence` pipeline | +50 |
| In `lead_scraper.oliabo_leads` | +20 |
| In `got_backup` pipeline | +5 |
| Has email | +5 |

### MLM/Network Score
| Signal | Points |
|--------|--------|
| `mlm_signals` from social | +50 |
| In `oliabo` pipeline | +20 |
| In `got_backup` pipeline | +10 |
| In `got_traffic` pipeline | +10 |
| Has phone | +5 |
| Has email | +5 |

## Score Normalization

Each interest score capped at 100:
```python
def cap_score(score: int) -> int:
    return min(score, 100)
```

## Composite Calculation

```python
def calculate_composite(scores: dict) -> int:
    weights = {
        'oliabo': 1.0,
        'gotbackup': 0.8,
        'systems': 0.7,
        'crypto': 0.6,
        'mlm': 0.9
    }
    total = sum(cap_score(scores[k]) * weights[k] for k in weights)
    # Normalize to 0-100 scale
    max_possible = sum(100 * w for w in weights.values())  # 100 * 4.0 = 400
    return int((total / max_possible) * 100)
```

## Priority Tiers

| Composite Score | Tier | Action |
|----------------|------|--------|
| 80-100 | **Tier 1** — Immediate outreach | SMS Day 1, Call Day 3 |
| 60-79 | **Tier 2** — Week 1 outreach | SMS Day 1, SMS Day 4 |
| 40-59 | **Tier 3** — Nurture sequence | Email/SMS weekly |
| 20-39 | **Tier 4** — Low priority | Monthly check-in |
| 0-19 | **Tier 5** — Archive | Quarterly review |

## Implementation Notes

- Scores recalculated on import and after each engagement
- `composite_score` stored in `trafficstreemz_target_audience`
- Top 20% (Tier 1) = immediate SMS/voice outreach
- Scores updated after each contact attempt
- `mlm_signals` from `oliabo_social.mlm_signals` array