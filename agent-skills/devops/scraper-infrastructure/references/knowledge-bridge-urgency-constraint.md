# knowledge_bridge Urgency Constraint

## Valid Values

The `knowledge_bridge` table has a check constraint on the `urgency` column:

```sql
CHECK (urgency = ANY (ARRAY['routine'::text, 'important'::text, 'critical'::text]))
```

**Valid values:** `'routine'`, `'important'`, `'critical'`

**Invalid values (will cause insert failures):** `'normal'`, `'high'`, `'low'`, `'medium'`

## Usage

```python
# Correct:
urgency = 'important' if intel_type in ('pricing_intel', 'market_signal') else 'routine'

# WRONG - will violate constraint:
urgency = 'normal'  # ❌ causes psycopg2.errors.CheckViolation
```

## Priority Mapping

| Intel Type | Urgency |
|------------|---------|
| pricing_intel | important |
| market_signal | important |
| supply_chain | important |
| video_intel | routine |
| content_opportunity | routine |
| seo_intel | routine |
| general_intel | routine |

## Pitfall
Using `'normal'` as an urgency value is the most common insert error. Always use `'routine'` for non-critical intel.