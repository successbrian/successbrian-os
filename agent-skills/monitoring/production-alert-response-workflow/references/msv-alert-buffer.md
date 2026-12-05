# MSV Alert Buffer Behavior

Observed Sep 18 2026. MSV metrics can be significantly below target WITHOUT triggering `alert_triggered=true` in `production_hourly`.

## Data (latest bucket)
| Metric | Value | Target | % of Target |
|--------|-------|--------|-------------|
| msv_enrich_throughput | 1143 | 1250 | 91% |
| msv_enrich_completed_today | 8566 | 30000 | 28% |
| msv_enrich_24h | 21831 | 30000 | 73% |

None triggered alerts despite being far below target (28% daily completion).

## Implication for Freeze Assessment
When `production_hourly` shows no MSV alerts, MSV is NOT necessarily healthy. During freeze-state assessment, MSV must be checked explicitly — its absence from the alert list does not mean it is operating normally. This contrasts with revenue/vera/email which trigger alerts immediately at 0.

## Consequence
When MSV cooldown expires and it is the only eligible restart target, the fix will be executed even though MSV was not alerting — because it IS below target. Do not skip MSV restart just because it is absent from `alert_triggered=true`.