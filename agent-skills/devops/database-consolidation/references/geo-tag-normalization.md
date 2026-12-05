# Geo Tag Normalization & Priority Enrichment

## The Problem (Jun 2026)
Multiple geographic tags existed for the same area:
- `prior_lake` - 220 records (now deprecated)
- `edina_25mi`, `edina_50mi` - inconsistent usage
- No priority system for multi-agent enrichment

## Tag Consolidation Pattern

### Step 1: Identify all geo tags
```sql
SELECT unnest(tags) as tag, COUNT(*) as cnt 
FROM people.people 
GROUP BY tag 
HAVING tag ILIKE '%edina%' OR tag ILIKE '%prior%';
```

### Step 2: Map legacy zones to current zones
Prior Lake is within Edina's 25-mile radius:
- `prior_lake` → `geo:edina_25mi` for closer records
- `prior_lake` → `geo:edina_50mi` for farther records

### Step 3: Update legacy tags (batch UPDATE)
```sql
UPDATE people.people 
SET tags = array_remove(tags, 'prior_lake') || ARRAY['geo:edina_25mi']
WHERE 'prior_lake' = ANY(tags);
```

### Step 4: Normalize inconsistent formats
Some records had `edina_25mi` (no prefix) while others had `geo:edina_25mi`:
```sql
UPDATE people.people 
SET tags = COALESCE(tags, '{}') || ARRAY['geo:edina_25mi']
WHERE 'edina_25mi' = ANY(tags) AND NOT 'geo:edina_25mi' = ANY(tags);

UPDATE people.people 
SET tags = array_remove(tags, 'edina_25mi')
WHERE 'edina_25mi' = ANY(tags);
```

## Priority Enrichment Tags

### Two-tier priority system
- `priority:altair` - 66% of Minnesota zone records
- `priority:drjerryzoom` - 34% of Minnesota zone records

See `references/geo-tag-normalization.md` for full details.