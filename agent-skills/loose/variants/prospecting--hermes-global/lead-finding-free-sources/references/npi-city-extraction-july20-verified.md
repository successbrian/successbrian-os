# NPI City Extraction Pattern (Verified July 20, 2026)

## ⚠️ Critical Pitfall — Loose City Filtering

The NPI `city` query parameter returns providers within the **broader regional area**, not strictly the queried city. A "fresno" query may include providers from neighboring cities. Always extract the actual city from the `addresses` array:

```python
# WRONG — uses query city (may be wrong)
city = "fresno"  # from query param

# CORRECT — extracts actual city from LOCATION address
actual_city = city  # fallback
for addr in result.get("addresses", []):
    if addr.get("address_type") == "LOCATION":
        actual_city = addr.get("city", "").lower() or city
        break
```

## Impact of Incorrect City Handling

When inserting NPI leads into `people_unified`:
- **Wrong**: `city='physician'` (taxonomy used as city)
- **Wrong**: Including non-metro providers in territory count  
- **Correct**: `city='fresno'`, `city='clovis'`, etc. — actual provider location

## Database Insert Pattern (July 20 Verified)

```sql
INSERT INTO people.people (first_name, last_name, state, city, occupation, source, lead_score, status) 
VALUES ('{first}', '{last}', 'CA', '{actual_city}', '{taxonomy}', 'chicago_search', 40, 'suspect');

INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state) 
VALUES ({person_id}, 'oliabo_chicago', 'suspect', 40, '{actual_city}', 'CA');
```

## Metro Verification Query

After NPI insertion, verify metro coverage:
```sql
SELECT LOWER(city), COUNT(*) 
FROM people.pipelines 
WHERE pipeline = 'oliabo_chicago' 
AND LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
GROUP BY LOWER(city) ORDER BY COUNT(*) DESC;
```