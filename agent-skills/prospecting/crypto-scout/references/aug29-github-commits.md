# Aug 29, 2026 — GitHub Commit Harvesting for Crypto/DeFi

## Summary
**10 leads inserted** from various crypto/DeFi repositories via GitHub API commit harvesting during cron session.

## Method
Three-stage pipeline:
1. Search for relevant crypto repositories using GitHub Search API
2. Fetch recent commits from each repository
3. Extract and filter commit author names/emails, then batch insert

## Repositories Harvested & Results
| Repository | Leads | Notes |
|------------|-------|-------|
| `unicity-sphere/sphere` | 2 | DeFi wallet (a.khrushkov@gmail.com, pavel@unicity-labs.com) |
| `laminar-protocol/laminar-chain` | 2 | Rust-based DeFi protocol (ermalkaleci@gmail.com, spxwang@gmail.com) |
| `exactly/liquidation-bot` | 1 | DeFi liquidation bot (bronzelle@gmail.com) |
| `256foundation/mujina` | 2 | Bitcoin mining FPGA (rkuester@insymbols.com, michael.schmid@amazee.io) |
| `askmike/gekko` | 1 | Trading bot framework (interfect@gmail.com) |
| `jesse-ai/jesse` | 1 | Trading bot (liveproduction@special.lu) |
| `ethereum/go-ethereum` | 1 | Ethereum client (rohan.singh1104@gmail.com) |

## Filtering Applied
- Block: noreply.github.com, users.noreply.github.com, .local, oraclevcn.com
- Block: Chinese/Korean free domains (qq.com, 163.com, 189.cn, foxmail.com, sina.com, 88.com, naver.com)
- Block: role-based prefixes (webmaster@, admin@, info@, contact@, support@, hello@, noreply@, no-reply@, you@, test@, action@, actions@, ec2-user@, git@, github@)
- Block: IP-literal domains (192.168.x.x, 10.x.x.x, etc.)
- Block: business-suffix last names (solutions, technologies, labs, inc, corp, llc, services, group, partners, systems, software, studios, works, digital, media, consulting, ventures, capital, holdings, enterprises, networks, analytics, innovations, agency, creative, interactive, design, productions, unlimited, international)
- Require: proper title-case names, ≥2 chars per part, no ALL-CAPS, no ALL-lowercase
- Dedup by email AND by (first,last) within batch
- Additional dedup against existing crypto-scout leads in people_unified database

## Batch SQL Pattern (Cron-Safe)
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
- **New crypto-scout leads**: 10 (increased count from 1,660 to 1,670)
- **New email records**: 10 (increased count from 1,686 to 1,696)
- **100% email coverage** for new leads
- **0 duplicates** within batch or against existing crypto-scout leads

## Key Insights
1. **DeFi Focus**: Top performing repositories were in DeFi wallets (Unicity Sphere) and infrastructure (Laminar Chain)
2. **Bitcoin Mining**: 256foundation projects continue to yield quality leads
3. **Trading Bots**: Established projects like Jesse and Gekko remain reliable sources
4. **API Advantage**: GitHub commit API remains superior to web scraping for crypto leads in cron environment due to rate limits and JS challenges on other platforms
5. **Repository Maturity**: Focus on projects with >1000 stars and recent activity yielded best signal-to-noise ratio

## Repository Selection Strategy Used
- Search queries: `bitcoin+crypto+defi+language:python`, `crypto+trading+bot+language:python`, `ethereum+solidity+smart+contract`, `crypto+wallet+language:typescript`, `defi+protocol+language:rust`, `bitcoin+mining+open+source`
- Sort: `updated` (to get recently active repos)
- Per page: 8-10 results per query
- Target: mature projects with >1000 stars and recent commits
- Avoid: fork-heavy repos and those dominated by service accounts