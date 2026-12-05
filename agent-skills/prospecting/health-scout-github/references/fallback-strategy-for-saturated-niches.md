# Fallback Strategy for Saturated Niches in Health Scout

When GitHub harvesting indicates niche saturation (as shown in the script status messages like "🔴 NICHE FULLY SATURATED — no pages remain in any vein. ROTATE THIS CRON."), health scouts should implement this fallback strategy:

## 1. Check Existing JSON Prospect Files
Search `/home/successbrian/` for JSON files containing health-related prospects:
- `atlanta_prospects_complete.json`
- `chicago_health_prospects.json` 
- `hopkins_deep_leads.json`
- `healthprofs_chicago_results.json`
- `youtube_leads.json`
- And similar files with health/prospect/lead in the name

## 2. Extract Health-Related Prospects
For each JSON file, parse and filter for health-relevant entries using keywords:
- **Blood sugar related**: `blood sugar`, `glucose`, `insulin`, `a1c`, `diabetes`, `prediabetic`
- **Inflammation related**: `inflammation`, `inflammatory`, `crp`, `cytokine`
- **GLP-1 related**: `glp-1`, `semaglutide`, `ozempic`, `wegovy`, `tirzepatide`, `rybelsus`, `mounjaro`, `zepbound`
- **Weight/metabolic health**: `weight loss`, `metabolic`, `metabolism`, `bmi`, `obesity`
- **General health/wellness**: `health coach`, `nutritionist`, `wellness`, `holistic`, `functional medicine`

## 3. Validate and Format Data
For each matching prospect:
- Ensure both `first_name` and `last_name` are present (split full name if needed)
- Verify email format and deliverability (avoid noreply addresses, role accounts like `info@`, `admin@`)
- Extract name components properly (handle honorifics, suffixes, multi-part names)
- Format tags based on detected health specialties

## 4. Database Insertion Pattern
Use the proven insertion pattern from blood-sugar-scout:
```bash
# Step 1: Insert person with sequence
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.people (id,first_name,last_name,source,tags,status) VALUES (NEXTVAL('people.people_id_seq'),'First','Last','health-scout',ARRAY['health','tag1','tag2'],'new') RETURNING id;"

# Step 2: Insert email (use returned ID)
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.emails (person_id,email,source) VALUES (ID,'email@domain.com','health-scout') ON CONFLICT DO NOTHING;"
```

## 5. Verification
After insertion, verify with:
```sql
SELECT p.first_name, p.last_name, e.email, p.tags 
FROM people.people p 
JOIN people.emails e ON p.id = e.person_id 
WHERE p.source = 'health-scout' 
ORDER BY p.id DESC LIMIT 10;
```

**Key Insight**: When primary sources become saturated, existing prospect files often contain high-quality, verified leads that were previously missed or underutilized. This fallback strategy maintains prospecting velocity during niche exhaustion periods.