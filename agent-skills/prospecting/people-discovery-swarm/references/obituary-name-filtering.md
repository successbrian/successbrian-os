# Obituary Name Filtering Patterns

## Problem
When extracting names from obituary search results via LLM, the following invalid patterns are commonly produced:

### Invalid Name Patterns
1. **Incomplete names**: "Port Saint -", "New Trier -", "Friendship Village -"
2. **Company/place names**: "Allentown Hospital -", "Valley News -", "Itasca Project -"
3. **Newspaper names**: "Port Saint -", "Valley News -"
4. **Facility names**: "Friendship Village -", "Allentown Hospital -"

### Detection Patterns
```sql
-- Filter out invalid names in SQL
SELECT * FROM people.people
WHERE source = 'people_discovery_swarm'
AND extra_data->>'source_type' = 'obituary'
AND first_name != ''
AND last_name != ''
AND NOT (last_name LIKE '% -' OR first_name = '')
```

### Python Filtering
```python
# Common false positive patterns to skip
SKIP_PATTERNS = [
    r' -$',  # Trailing dash/hyphen
    r'^[A-Z][a-z]+ (Saint|View|Heights|Hills|Park|Grove)$',  # Place names
    r'.*[Hh]ospital$',  # Hospitals
    r'.*[Nn]ews$',  # Newspapers
    r'.*[Pp]roject$',  # Project names
    r'^[A-Z][a-z]+$',  # Single word (incomplete)
]

def is_valid_obituary_name(first_name, last_name):
    """Check if extracted name looks like a real person."""
    if not first_name or not last_name:
        return False
    full_name = f"{first_name} {last_name}"
    for pattern in SKIP_PATTERNS:
        if re.search(pattern, full_name):
            return False
    return True
```

## Database Validation
```sql
-- Check for invalid obituary leads
SELECT first_name, last_name, source, created_date
FROM people.people
WHERE 'obituary_lead' = ANY(tags)
AND (first_name = '' OR last_name = '' 
     OR last_name LIKE '% -' 
     OR first_name ~ '^[A-Z][a-z]+$' AND last_name = '')
ORDER BY created_date DESC
LIMIT 100;
```

## LLM Prompt Improvement
When prompting for name extraction from obituaries, add:

> RULES:
> - Include ONLY real human names (First Last format required)
> - Skip: company names, organization names, hospital names, newspaper names
> - Skip: incomplete names ending with " -" or hyphen
> - Skip: place names (Saint, View, Heights, Hills, Park, etc.)
> - Return [] if no valid people found