# Cross-Promo Threshold Pattern — July 20, 2026

## Evaluation Criteria
| Condition | Requirement |
|-----------|-------------|
| Minimum wellness/MLM leads | ≥10 in contaminated state |
| Email coverage minimum | ≥50% of contaminated leads |
| Scout status | Must be active for genuine competition |

## July 20, 2026 Evaluation

### GA (Atlanta) Evaluation
- **GA contamination count**: 1
- **GA wellness/MLM leads**: 0
- **Atlanta scout status**: OFFLINE
- **Competitor event same day**: YES (Women's Wellness & Wealth Expo & Retreat)
- **Verdict**: NOT VIABLE — fails both lead count (0 < 10) and occupation category (non-wellness/MLM)

### TN (Nashville) Evaluation
- **TN contamination count**: 25
- **TN wellness/MLM leads**: 0
- **Nashville scout status**: OFFLINE
- **Aug 15 event exists**: NO (last: June 26, Brentwood)
- **Verdict**: NOT VIABLE — no event + scout offline

### IL (Chicago) Evaluation
- **IL contamination count**: 7
- **IL wellness/MLM leads**: 0 (geographic mislabelings)
- **Chicago scout status**: OFFLINE
- **Aug 15 event exists**: NO (last: June 24)
- **Verdict**: NOT VIABLE — no event + scout offline

## Critical Insight

**Always verify occupation category, NOT just state.** GA contamination passed state check but FAILED occupation check:
- 1 GA record exists in pipeline
- Occupation is NOT wellness, fitness, MLM, or related
- Cross-promo to Atlanta would target wrong demographic

## Threshold Response Code Pattern

```python
def evaluate_cross_promo(state, contamination_count, wellness_mlm_count, scout_status, event_date):
    threshold_met = wellness_mlm_count >= 10
    scout_active = scout_status == "active"
    no_competitor = event_date != "2026-08-15" or event_date is None
    
    if threshold_met and scout_active and no_competitor:
        return "VIABLE"
    else:
        return "NOT VIABLE"
```