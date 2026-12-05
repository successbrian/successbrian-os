# Blood Sugar Scout — Operational Notes

## Database Sequence Pitfall (June 27, 2026)

The `people.people` table's `id` column has no DEFAULT sequence value and requires explicit sequence usage. After mass deletions, the sequence can drift below the max(id), causing insert failures.

**Solution:** Reset the sequence before bulk inserts or use explicit NEXTVAL:
```sql
SELECT setval('people.people_id_seq', (SELECT MAX(id) + 1 FROM people.people), true);
```

## DuckDuckGo Timeout Pitfall (June 27, 2026)

DuckDuckGo search backend times out on broad health-related queries. Use narrower queries as workaround.

### Actual Error Patterns Observed
```
DuckDuckGo search failed: Request timed out: ConnectTimeout('timed out')
```
Occurs on queries with 3+ OR terms combining health keywords.

### Working Alternatives
1. **Single-term focused searches:**
   ```
   "Ozempic" site:reddit.com
   "GLP-1" inflammation
   ```

2. **Local file search fallback:**
   ```bash
   search_files pattern='blood sugar|inflammation|GLP.?1|Ozempic' in /home/successbrian/
   ```
   Key files: `youtube_leads.json`, `atlanta_prospects_complete.json`, `chicago_health_prospects.json`

3. **Bash script insertion** when web APIs fail (see `references/blood-sugar-scout-db-pattern.md`)

## Tag Taxonomy
- health, prediabetic, blood-sugar, glp-1, ozempic, inflammation, type2-diabetes, weightloss, coach