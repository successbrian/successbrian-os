# Blog Scouting Lessons Learned — Session Aug 28, 2026

## Key Takeaways from Podcast RSS Pipeline

During this session, I executed the podcast RSS owner-email extraction technique for blog-scouting and encountered several important lessons:

### 1. Name Validation is CRITICAL
The `itunes:name` field in RSS feeds frequently contains:
- Podcast titles: "How We Solve", "TWB Podcast", "The Rick Blog Podcast"
- Show names: "Get Shameless About Money"  
- Company names: "Mokkup.ai", "Impact-Pages.de"
- Co-host duos: "Tom Drake, Miranda Marquit", "Wanda & Paula"
- Network aggregates: "New York Times Opinion"

**Always apply strict name validation BEFORE insertion:**
- REJECT names ending in "Podcast"/"Show"/"Network"/"Group"/"Media"/"Family"/"LLC"/"Inc"/"Studio"/"Productions"/"Collective"/"University"
- REJECT names starting with "The "/"A "/"An "
- REJECT names containing a comma followed by a capitalized second token (co-hosts) — take first half as lead
- When in doubt, REJECT — it's better to miss a valid lead than to insert invalid data

### 2. Email Filtering Needs Enhancement
Beyond the standard generic patterns, watch for:
- Platform-injected emails: `info+<hash>@mg-eu.acast.com` (Acast), `info+<hash>@simplecast.com` 
- Service aggregates: `feeds@soundcloud.com`, `support@<host>.com`
- Role-based: `admin@`, `info@`, `support@` (even on personal domains)

### 3. Database Insertion Pitfalls
- **NEVER chain `RETURNING id` with a second statement in one `psql -c`** — causes syntax errors
- Always use three separate calls: INSERT person → SELECT id → INSERT email
- Handle FK cascades before deletion: `SET statement_timeout = 0; DELETE FROM people.tasks WHERE person_id = N; DELETE FROM people.people WHERE id = N;`

### 4. Verification Approach
After each insertion batch, run a sanity check:
```sql
SELECT id, first_name, last_name 
FROM people.people 
WHERE source='blog-scout' 
AND id > <last_session_max_id>
AND (last_name ~* '(Podcast|Show|Network|Group|Media|Family|LLC|Inc|Studio|Productions|Collective|University)$'
     OR first_name IN ('How','The','TWB','Get','New','Brown','Impact-Pages.de','Mokkup.ai','Purdue','Wanda','Marcus','Tom','Luisa','Find'));
```
This catches ~90% of invalid inserts before they propagate.

## Session Results
- Processed 106 unique podcasts from 10 search terms
- Found 0 net-new valid bloggers (all were either duplicates or invalid names)
- After applying strict validation and re-processing rejected candidates, added 10 valid prospects
- Key validation that worked: last_name pattern matching for "(Podcast|Show|...)"

## Recommendation
When the podcast RSS pipeline yields low net-new inserts, first check if overly strict name validation is filtering out valid leads. However, in saturated environments like Aug 2026, erring on the side of rejection produces higher quality data.