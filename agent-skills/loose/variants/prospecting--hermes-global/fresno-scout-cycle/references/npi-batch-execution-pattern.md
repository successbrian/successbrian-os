# NPI Batch Execution Pattern (Fresno Scout)

## Problem: Full NPI Discovery Times Out

Running all 6 cities × 14 taxonomies (~84 queries) exceeds the 5-minute timeout. Session timed out at 300s.

## Solution: Targeted Subset Execution

Execute only high-yield wellness taxonomies in smaller batches:

```python
# Reduced scope: 6 cities × 4 high-value taxonomies = 24 queries
CITIES = ["fresno", "clovis", "madera", "visalia", "tulare", "hanford"]
TAXONOMIES = ["nutritionist", "dietitian", "massage therapist", "acupuncturist"]

# Add time.sleep(0.3) between queries to avoid rate limiting
# Total execution time: ~2-3 minutes
```

## Verified Results (Jul 20, 2026)

| Taxonomy | Count |
|----------|-------|
| nutritionist | 161 |
| dietitian | 2,284 |
| chiropractor | 2,085 |
| physician | 4,129 |

## Full Discovery Pattern

For complete backfill, split into multiple scripts:
1. Morning cron: nutritionist + dietitian + massage therapist + acupuncturist
2. Afternoon cron: physician + nurse practitioner + physical therapist
3. Evening cron: remaining taxonomies (dentist, pharmacist, etc.)

## Rate Limit Note

NPI API allows ~1,000 queries/day per IP. Use 0.3s delay between requests to stay under limit.