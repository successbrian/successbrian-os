# Business Credit Scout Session - September 4, 2026

## Workflow Executed
1. Ran `credit_scout_hn.py` to find fresh prospects via HackerNews comment search
2. Ran `credit_scout_followup_harvest.py` to harvest additional leads from already-cloned GitHub repositories

## Results
- HN Comment Search: 3 prospects
- GitHub Harvest Followup: 10 prospects  
- **Total: 13 new business credit prospects inserted into database**

## Effective Phrases for HN Search (verified working)
- "email me at"
- "reach me at" 
- "contact me at"
- "my email is" + "gmail"
- "drop me an email"
- "shoot me an email"

## Key Learnings
### GitHub Harvest Followup Efficiency
- The `credit_scout_followup_harvest.py` script reuses already-cloned GitHub repositories in `/tmp/bizcredit_repos*`
- This approach has **zero re-clone cost** - only reads from existing caches
- One run harvested 10 clean grade-3 founders from 14 cached clones (370 unique valid emails found)
- Described in skill as: "cheapest cycle available while caches persist"

### Database Operations Performed
For each prospect:
1. Inserted into `people.people` with:
   - `source`: 'credit-scout'
   - `tags`: ARRAY['business_credit', 'entrepreneur']
   - `status`: 'new'
2. Inserted corresponding email into `people.emails` with:
   - `source`: 'credit-scout'
   - `ON CONFLICT DO NOTHING` to prevent duplicates

## Scripts Used
- `credit_scout_hn.py` - Fresh prospect discovery via HN Algolia comment search
- `credit_scout_followup_harvest.py` - Zero-cost harvest from cached GitHub clones

## Recommendations for Future Runs
1. Always run HN search first for fresh prospects
2. Follow with harvest script to maximize yield from existing caches
3. Monitor cache freshness - consider periodic re-cloning of retired repos
4. The combination yields both recent (HN) and deeper historical (GitHub) leads