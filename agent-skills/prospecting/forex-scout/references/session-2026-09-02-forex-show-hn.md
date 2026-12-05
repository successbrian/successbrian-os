# Show HN Forex/Trading Prospecting — Verified Workflow
**Date:** Sep 2, 2026  
**Agent:** Altair (Forex Scout)  
**Result:** 7 high-quality forex/trading prospects inserted  

## Context

After confirming GitHub monthly windows exhausted back to 2018 (MAR-2018 + FEB-2018: 37 repos, 2.7% yield), tested Show HN via HN Algolia API as an alternative source for forex/trading prospecting. Reddit/Twitter/YouTube remain blocked/broken.

## Workflow

### Step 1: Search Show HN via HN Algolia
```bash
# Search for forex-related Show HN posts
curl -s "https://hn.algolia.com/api/v1/search?query=Show%20HN%20forex&hitsPerPage=20"

# Search for trading-related Show HN posts  
curl -s "https://hn.algolia.com/api/v1/search?query=Show%20HN%20trading&hitsPerPage=20"
```

### Step 2: Extract GitHub Repo URLs
From the Algolia response, extract `url` fields pointing to GitHub repos:
- https://github.com/asavinov/intelligent-trading-bot
- https://github.com/hopit-ai/india-trade-cli
- https://github.com/QMResearch/qmrExchange
- https://github.com/vibetrade-ai/vibe-trade
- https://github.com/d-e-s-o/apcacli
- https://github.com/aquarians/Public

### Step 3: Apply Standard Forex-Scout GitHub Workflow
For each repo:
1. `git clone --filter=blob:none --no-checkout <repo-url>`  
2. `git log --all --format='%an|%ae' --no-merges` to get all contributor emails
3. Apply `is_forex_repo()` description pre-filter (keep/reject regex)
4. Apply name inference from git author name → email local-part
5. Apply junk/burner email filters
6. Insert using standard forex-scout DB pattern

### Step 4: Results (Verified)
| Name | Email | Repo | Notes |
|------|-------|------|-------|
| Alexandr Savinov | savinov@conceptoriented.org | asavinov/intelligent-trading-bot | Concept-oriented.org domain |
| Archie Indian | mitra.arkid@gmail.com | hopit-ai/india-trade-cli | Mitra.arkid@gmail.com |
| Sahil Kathpal | sahilkathpal06@gmail.com | vibetrade-ai/vibe-trade | Sahilkathpal06@gmail.com |
| Raunaq Vaisoha | raunaqvaisoha@gmail.com | vibetrade-ai/vibe-trade | Raunaqvaisoha@gmail.com |
| Daniel Müller | deso@posteo.net | d-e-s-o/apcacli | Deso@posteo.net |
| Mihai Bunea | mihai.bunea@aquarianz.com | aquarians/Public | Mihai.bunea@aquarianz.com |
| Gold Edem Hogan | edge37@outlook.com | asavinov/intelligent-trading-bot | Edge37@outlook.com |

## Key Learnings

1. **Show HN is human-curated**: Posts represent actual projects developers are proud to showcase
2. **Higher quality signal**: Show HN selection acts as pre-filter for legit projects
3. **Works when GitHub exhausted**: Bypasses monthly window limitations
4. **Requires standard GitHub processing**: Still need clone/email/name steps
5. **Complements existing workflow**: Can be used as window advancement trigger

## Verification
All 7 prospects inserted successfully using the exact user-requested DB pattern:
```sql
INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('Fn','Ln','forex-scout',ARRAY['forex'],'new');
SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' LIMIT 1;
INSERT INTO people.emails (person_id,email,source) VALUES (ID,'e','forex-scout') ON CONFLICT DO NOTHING;
```

## Next Steps
- Add Show HN search to regular prospecting rotation when GitHub windows show <5% yield
- Consider creating dedicated Show HN prospecting skill
- Monitor for Show HN posts in other verticals (crypto, AI, etc.)