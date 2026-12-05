# Water Heater Sync — people_unified Schema Reference

## Working Sync Pattern (Aug 2026)

When syncing from `waterheater_db.leads` to `people.people`:

### Correct INSERT (verified working)
```sql
INSERT INTO people.people (
    first_name, last_name, city, state, country,
    primary_email, source, sources,
    lead_score, created_date,
    extra_data
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT DO NOTHING;
```

### Key Column Mappings
| waterheater_db.leads | people.people |
|----------------------|---------------|
| `email` | `primary_email` |
| `lead_id` | `extra_data->'water_heater'->>'lead_id'` |
| `property_type` | `extra_data->'water_heater'->>'property_type'` |
| `building_age_years` | `extra_data->'water_heater'->>'building_age_years'` |
| `zone_code` | `extra_data->'water_heater'->>'zone_code'` |
| `lead_category` | `extra_data->'water_heater'->>'lead_category'` |
| `current_wh_issues` | `extra_data->'water_heater'->>'water_heater_issues'` |
| `replacement_timeline` | `extra_data->'water_heater'->>'replacement_timeline'` |
| `phone` | `extra_data->'water_heater'->>'phone'` |
| `address_line1` | `extra_data->'water_heater'->>'address_line1'` |
| `zip_code` | `extra_data->'water_heater'->>'zip_code'` |
| `budget_range_min/max` | `extra_data->'water_heater'->>'budget_range_min/max'` |

### JSONB extra_data Structure
```python
extra_data = json.dumps({
    'water_heater': {
        'lead_id': str(lead['lead_id']),
        'property_type': lead['property_type'],
        'building_age_years': lead['building_age_years'],
        'water_heater_issues': lead.get('water_heater_issues', ''),
        'replacement_timeline': lead.get('replacement_timeline', ''),
        'zone_code': lead['zone_code'],
        'lead_category': lead['lead_category'],
        'budget_range_min': lead.get('budget_range_min', 0),
        'budget_range_max': lead.get('budget_range_max', 0),
        'phone': lead.get('phone', ''),
        'address_line1': lead.get('address_line1', ''),
        'zip_code': lead.get('zip_code', ''),
        'synced_from': 'waterheater_db.leads',
        'synced_at': datetime.now().isoformat()
    }
})
```

### Query water heater data from people.people
```sql
-- All synced WH leads
SELECT COUNT(*) FROM people.people WHERE source = 'water_heater_survey';

-- Sample with zone and category
SELECT first_name, state, lead_score,
       extra_data->'water_heater'->>'zone_code' AS zone,
       extra_data->'water_heater'->>'lead_category' AS category
FROM people.people WHERE source = 'water_heater_survey' LIMIT 5;

-- Target Got Backup leads (building age >= 30, hot/warm)
SELECT * FROM people.people
WHERE source = 'water_heater_survey'
  AND (extra_data->'water_heater'->>'building_age_years')::int >= 30
  AND extra_data->'water_heater'->>'lead_category' IN ('hot', 'warm');
```

## Common Errors
- `column "email" does not exist` → use `primary_email`
- `column "property_address_same_as_contact" does not exist` → add column via `ALTER TABLE leads ADD COLUMN IF NOT EXISTS ...`
- `permission denied for sequence leads_id_seq` → `GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO successbrian`
- `ON CONFLICT (email)` fails → no unique index on email, use `ON CONFLICT DO NOTHING`
