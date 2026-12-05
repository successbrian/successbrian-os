# Aug 27, 2026 — GitHub Commit Harvesting for Crypto/DeFi

## Summary
**27 leads inserted** from 4 major crypto/DeFi repositories via GitHub API commit harvesting.

## Method
```bash
# For each repo:
curl -s -H "Accept: application/vnd.github.v3+json" \
  "https://api.github.com/repos/OWNER/REPO/commits?per_page=50"
```
Extract commit author emails/names, filter, batch insert via `psql -f`.

## Repos Harvested
| Repo | Leads | Notes |
|------|-------|-------|
| bitcoin/bitcoin | 4 | Core Bitcoin devs |
| ethereum/go-ethereum | 7 | Ethereum client devs, includes @ethereum.org emails |
| aave/aave-v3-core | 6 | DeFi lending protocol |
| compound-finance/compound-protocol | 10 | DeFi lending, includes @berkeley.edu, @compound.finance |

## Filtering Applied (from ai-lead-scout-github)
- Block: noreply.github.com, users.noreply.github.com, .local, oraclevcn.com
- Block: Chinese/Korean free domains (qq.com, 163.com, 189.cn, foxmail.com, sina.com, 88.com, naver.com)
- Block: role-based prefixes (webmaster@, admin@, info@, contact@, support@, hello@, noreply@, no-reply@, you@, test@, action@, actions@, ec2-user@, git@, github@)
- Block: IP-literal domains (192.168.x.x, 10.x.x.x, etc.)
- Block: business-suffix last names (solutions, technologies, labs, inc, corp, llc, services, group, partners, systems, software, studios, works, digital, media, consulting, ventures, capital, holdings, enterprises, networks, analytics, innovations, agency, creative, interactive, design, productions, unlimited, international)
- Require: proper title-case names, ≥2 chars per part, no ALL-CAPS, no ALL-lowercase
- Dedup by email AND by (first,last) within batch

## Batch SQL Pattern
```sql
BEGIN;
INSERT INTO people.people (id, first_name, last_name, source, tags, status, primary_email, extra_data)
VALUES ((SELECT nextval('people.people_id_seq')), 'First', 'Last', 'crypto-scout', ARRAY['crypto'], 'new', 'email@example.com',
        json_build_object('repo', 'owner/repo', 'topic', 'crypto'));
INSERT INTO people.emails (person_id, email, source)
VALUES ((SELECT currval('people.people_id_seq')), 'email@example.com', 'crypto-scout')
ON CONFLICT DO NOTHING;
COMMIT;
```
Execute: `psql -h /var/run/postgresql -U successbrian -d people_unified -f /tmp/batch.sql`

## Results
- IDs: 270513890–270513916
- Total crypto-scout leads in DB: 1,418
- 100% email coverage
- 0 duplicates within batch

## Key Insight
GitHub commit API is the **primary working source** for crypto/DeFi leads — same as AI niche. Reddit (JS challenge), YouTube (generic), Substack (JS-walled) all failed. Direct clone would yield more but API commits at per_page=50 is fast and effective for top repos.