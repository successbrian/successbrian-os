# Crypto Prospecting Session - September 8, 2026

## Summary
Ran crypto prospecting using expanded approach: GitHub Search API + Extended YouTube channel list. Successfully inserted 15 new prospects (10 from GitHub Search API, 5 from YouTube).

## Process Overview
1. Initial script (`crypto_scout_prospects.py`) found 5 YouTube prospects but all were duplicates (0 new inserts)
2. Comprehensive script (`crypto_scout_comprehensive.py`) found 1 new GitHub prospect (rate limited without GITHUB_TOKEN)
3. Created and ran expanded script (`crypto_scout_expanded.py`) with:
   - GitHub Search API (5 queries, found new repos not in clone pool)
   - Extended YouTube list (20 channels, 5 verified working)
   - ProtonMail priority filtering
   - Extended bad-email domain list

## Results

### GitHub Search API (10 new prospects)
| Repo | Prospect | Email | Type |
|------|----------|-------|------|
| yjjnls/awesome-blockchain | yjjnls | x-jj@foxmail.com | Individual |
| yjjnls/awesome-blockchain | shivaenigma | shivaenigma@gmail.com | Individual |
| yjjnls/awesome-blockchain | Prasanna Brabourame | prasanna18101994@gmail.com | Individual |
| yjjnls/awesome-blockchain | tinkerbaj | tinkerbaj@gmail.com | Individual |
| okx/go-wallet-sdk | yi.lu1 | yi.lu1@okg.com | Corporate (OKX) |
| okx/go-wallet-sdk | kaijie.liau | kaijie.liau@okg.com | Corporate (OKX) |
| okx/go-wallet-sdk | minmin.yan | minmin.yan@okg.com | Corporate (OKX) |
| okx/go-wallet-sdk | debuggor | luckdebuggor@gmail.com | Individual |
| diadata-org/diadata | Samuel Brack | samuel.brack@diadata.org | Domain email |
| diadata-org/diadata | syan177 | sonia.yan@diadata.org | Domain email |

### Extended YouTube (5 new prospects)
| Channel Handle | Email | Derived Name |
|----------------|-------|--------------|
| BenjaminCowen | ben@intocryptoverse.com | BenjaminCowen Channel |
| TraderUniversity | contact@traderuniversity.io | TraderUniversity Channel |
| TheChartGuys | contact@thechartguys.com | TheChartGuys Channel |
| SmartContracter | smartcontracter@gmail.com | SmartContracter Channel |
| CredibleCrypto | crediblecrypto@gmail.com | CredibleCrypto Channel |

### Blocked/Zero Yield
- **Twitter/X**: Network policy blocks all access (0/13 handles)
- **Reddit**: HTTP 403 / login redirect on all subreddit mod pages (0/4)

## Database State After
- `people.people` (source=crypto-scout): **2,740** records (+15)
- `people.emails` (source=crypto-scout): **2,706** records (+15)

## Key Learnings
1. **YouTube `/about` page only exposes emails for ~15% of channels** — many high-profile channels publish business emails on websites/link-in-bio but not in YouTube HTML. The 4-channel yield from Sep 7 is the ceiling for this method.

2. **GitHub Search API finds NEW repos** not in the static clone pool. The static 8-repo list in `crypto_scout_comprehensive.py` gets exhausted; Search API discovers active repos like `yjjnls/awesome-blockchain`, `okx/go-wallet-sdk`, `diadata-org/diadata`.

3. **ProtonMail emails are high-signal** — privacy-conscious crypto developers. Prioritize `protonmail.com`, `proton.me`, `protonmail.ch` domains.

4. **Extended bad-email filtering critical** — Added Chinese providers (qq.com, 163.com, 126.com, sina.com, sohu.com) and generic Microsoft (outlook.com, hotmail.com, live.com, msn.com) unless ProtonMail. Corporate domains (okg.com, diadata.org, ethereum.org, uniswap.org) are HIGH quality.

5. **Intra-set dedup by email essential** — Same author appears in multiple commits from same repo. Must dedupe BEFORE selection, not after.

6. **Rate limiting strategy works** — 2s sleep between repo scans, 2s between search queries. Unauthenticated 60 req/hr limit allows ~5 queries + 20 repos per run.

## Files Created/Modified
- Updated `prospecting/crypto-social-prospecting` skill:
  - Added 6 newly verified YouTube channels to Working Channels table
  - Added 28 channels to "No Email in /about Page" table
  - Added GitHub Search API Complement section with proven queries, repos, filtering patterns
  - Added Expanded Combined Approach section documenting this session's 15-insert result
  - Updated Reference Implementation to reference expanded script
- Session results saved in `/home/successbrian/scripts/crypto_prospects_new.json` (from original script run)

## Verification
- Confirmed 15 new records in people.people with source='crypto-scout'
- Confirmed 15 corresponding email records in people.emails
- All records properly tagged with ['crypto'] and status='new'
- Verified via JOIN query showing recent entries

## Recommendations for Future Sessions
1. **Rotate GitHub Search queries** — After ~5 queries, Search API returns same repos. Conserve rate limit.
2. **Consider GITHUB_TOKEN** — With authenticated 5000 req/hr, could scale GitHub pipeline significantly.
3. **Cross-reference YouTube channels with websites** — For channels not exposing emails in /about, scrape their website contact pages.
4. **Monitor ProtonMail yield** — Track % of ProtonMail emails as quality signal.
5. **Schedule weekly** — GitHub Search API complementary to daily GitHub clone pipeline (crypto-scout-api-complement).