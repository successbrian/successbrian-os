# Blood Sugar Scout — Injection Pattern

## Working Bash Script Template (June 27, 2026)

When web APIs time out, use this bash template for inserting prospects into the health-scout database:

```bash
#!/bin/bash
# Health Scout Insertion Script

PROSPECTS=(
    "First|Last|email@domain.com|health tags"
    "REAL|WeightLoss|info@realweightlosspro.com|GLP-1 support"
)

for PROSPECT in "${PROSPECTS[@]}"; do
    IFS='|' read -r FN LN EMAIL TAGS <<< "$PROSPECT"
    
    # Insert person
    psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('$FN','$LN','health-scout',ARRAY['health'],'new');"
    
    # CRITICAL: Get ID with source filter to avoid duplicate name confusion
    PERSON_ID=$(psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT id FROM people.people WHERE first_name='$FN' AND last_name='$LN' AND source='health-scout' LIMIT 1;" | tr -d ' ')
    
    # Insert email if available
    if [ -n "$PERSON_ID" ] && [ -n "$EMAIL" ]; then
        psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.emails (person_id,email,source) VALUES ($PERSON_ID,'$EMAIL','health-scout') ON CONFLICT DO NOTHING;"
        echo "INSERTED: $FN $LN (ID: $PERSON_ID) - $EMAIL"
    fi
done
```

## SQL Verification Queries

```sql
-- Count total health-scout prospects
SELECT COUNT(*) FROM people.people WHERE source='health-scout';

-- Prospects with emails
SELECT COUNT(*) FROM people.emails WHERE source='health-scout';

-- By health tag
SELECT 
  (SELECT COUNT(*) FROM people.people WHERE source='health-scout' AND tags @> ARRAY['glp1']) as glp1,
  (SELECT COUNT(*) FROM people.people WHERE source='health-scout' AND tags @> ARRAY['blood-sugar']) as blood_sugar,
  (SELECT COUNT(*) FROM people.people WHERE source='health-scout' AND tags @> ARRAY['inflammation']) as inflammation;

-- Recent prospects with emails
SELECT p.first_name, p.last_name, e.email, p.tags 
FROM people.people p 
LEFT JOIN people.emails e ON p.id=e.person_id 
WHERE p.source='health-scout' 
ORDER BY p.id DESC LIMIT 10;
```

## Fallback Data Sources

When DuckDuckGo/Reddit/Twitter are blocked, mine these local files:

| File | Content Type | Health Keywords |
|------|-------------|----------------|
| `youtube_leads.json` | YouTube comments | blood sugar (Hippy2021, duketta), inflammation (vivianwarner7400) |
| `atlanta_prospects_complete.json` | Wellness coaches | GLP-1 support, medical weight loss |
| `chicago_health_prospects.json` | Health businesses | Ozempic, GLP-1 clinics, blood sugar |
| `nashville_leads/leads_results.json` | Nashville professionals | GLP-1 support, dietitians |

Search pattern: `search_files pattern='Ozempic|GLP.?1|inflammation|blood sugar' in /home/successbrian/`