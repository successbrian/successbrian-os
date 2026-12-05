# Integration Test Results — Jul 6-12 Sample Week

## Test Execution

```bash
python3 velocity_integration_test.py
```

**Result:** Exit 0 — all assertions passed.

## Sample Data Injected

| Stream | Events Emitted | Notes |
|--------|----------------|-------|
| marketplace | 7 listings, 5 qualified, 3 acquired, 2 flipped | Buy Scores 1.15-1.45, negative profit on flips |
| real_estate | 5 leads, 3 buyers, 1 closing | $13,500 commission on 1 deal |
| affiliate | 13 campaigns, 0 clicks, 0 conversions, 7 rev events | Revenue without clicks = test artifact |
| content | 9 posts, 0 traffic, 0 clicks, 4 rev events | Affiliate revenue on content |
| training | 6 inference requests, 6 revenue events | $0.000019 revenue per 1K tokens |

## Aggregated Metrics (Weekly)

| Metric | Marketplace | Real Estate | Affiliate | Content | Training |
|--------|-------------|-------------|-----------|---------|----------|
| entered | 7 | 5 | 13 | 9 | 6 |
| qualified | 5 (71%) | 3 (60%) | — | — | — |
| acquired | 3 | — | — | — | — |
| flipped/closed | 2 | 1 | 7 | 4 | 6 |
| pass_rate | 71% | 60% | 0% | 0% | 0% |
| avg_days | 5.5 | 8.0 | — | — | — |
| avg_profit | **-$62.50** | +$13,500 | +$68.14 | +$133.25 | +$0.063 |
| total_revenue | $430 | $13,500 | $477 | $533 | $0.50 |
| total_cost | $555 | $0 | $0 | $0 | $0.12 |

## Alerts Triggered (Correctly)

### Critical (4)
| Stream | Metric | Value | Threshold |
|--------|--------|-------|-----------|
| marketplace | avg_profit_per_deal | -$62.50 | < $0 |
| marketplace | avg_profit_per_deal | -$135.00 | < $0 |
| marketplace | avg_profit_per_deal | -$47.00 | < $0 |
| marketplace | avg_profit_per_deal | -$98.33 | < $0 |

**Note:** Each flipped deal generates a separate alert since alert check runs per-entity. In production, consider deduplication or aggregate-only alerts.

### Warning (9)
| Stream | Metric | Value | Threshold |
|--------|--------|-------|-----------|
| affiliate | buy_score_pass_rate | 0% | < 20% |
| content | buy_score_pass_rate | 0% | < 20% |
| training | buy_score_pass_rate | 0% | < 20% |
| affiliate | buy_score_pass_rate | 0% | < 20% |
| content | buy_score_pass_rate | 0% | < 20% |
| training | buy_score_pass_rate | 0% | < 20% |
| affiliate | buy_score_pass_rate | 0% | < 20% |
| content | buy_score_pass_rate | 0% | < 20% |
| training | buy_score_pass_rate | 0% | < 20% |

**Root cause:** Buy Score is a marketplace-only concept. Affiliate, content, and training streams don't have Buy Scores → 0% pass rate → triggers warning.

**Fix needed:** Stream-specific threshold rules (see `references/alert-thresholds.md`).

## Daily Update Test

`velocity_aggregator.py --daily` also executed successfully, computing rolling 7-day metrics.

## Dashboard Output Verification

```bash
python3 velocity_dashboard.py --weekly
```
Produced formatted table with all 5 streams, profit column color-coded (🔴 for marketplace negative, 🟢 for others positive).

```bash
python3 velocity_dashboard.py --alerts
```
Listed all 13 alerts with severity, stream, metric, current value, threshold.

## Telegram Test

```bash
python3 velocity_telegram.py --both
```
Exit 0. Messages sent to chat ID `1116052367` (Brian's DM).

## Key Learnings

1. **Emitter signatures matter** — Training emitter uses positional `revenue, cost` not keyword args. Caught in test, fixed in `velocity_emitter.py`.

2. **Real estate event types** — No `acquired` or `qualified` events. Use `lead` → `buyer` → `closing` flow with metadata flags.

3. **Alert deduplication** — Current schema alerts per entity. Consider aggregate-level alerts for production.

4. **Buy Score threshold** — Must be stream-aware. 20% pass rate threshold fires on all streams.

5. **Training revenue** — Micro-units ($0.000019 per 1K tokens). Trackable but negligible vs other streams.

## Next Test Milestones

| Milestone | Target | Success Criteria |
|-----------|--------|------------------|
| Real DealsDesk integration | Week of Jul 21 | Marketplace events auto-emitted from grading engine |
| Real Oliabo integration | Week of Jul 21 | Real estate events from lead pipeline |
| Real affiliate integration | Week of Jul 28 | Campaign/click/conversion events |
| Real content integration | Week of Jul 28 | Post/traffic/revenue events |
| Real training integration | Week of Aug 4 | Inference request/revenue events |
| Threshold tuning | Jul 25 deliberation | Stream-specific thresholds; no false positives |