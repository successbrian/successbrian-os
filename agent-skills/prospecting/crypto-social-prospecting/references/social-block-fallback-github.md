# Social Block Fallback — GitHub API Recipe (Sep 2026)

## When to Use
When Reddit and Twitter/X yield zero net-new prospects (both blocked or returning no contact emails), escalate to the GitHub Search API complement.

## Trigger Sequence
1. **Reddit** (old.reddit.com) → HTTP 403 / login redirect, no moderator emails extracted.
2. **Twitter/X** → HTTP 200 for profile pages, but zero contact emails in HTML.
3. **Result**: YouTube /about scrapes ~4-5 channels with emails, but all duplicates.

## Fallback Strategy
- **Primary pipeline**: GitHub Search API (unauthenticated, rate-conserved).
- **Queries**: 5 search strings, ~3 repos each → ~15 repos → fetch 20 commits per repo → parse commit author names/emails.
- **Runtime**: ~25 API calls total, ~60 seconds.
- **Yield**: New developers, real names + verified emails.

## Working Search Queries
```
bitcoin ethereum language:go
bitcoin ethereum language:python
defi ethereum smart contract
lightning network bitcoin
bitcoin language:c
```

## Probed Repo Patterns
- **Bitcoin Core**: bitcoin/bitcoin
- **Ethereum**: ethereum/go-ethereum, ethereum/solidity
- **Trading/Infrastructure**: rotki/rotki, trezor/trezor-firmware, okx/go-wallet-sdk, lifinance/contracts
- **DeFi Protocol**: Uniswap/v3-core, Aave/aave-v3, compound-finance/compound-protocol

## Script Integration (in crypto_scout_comprehensive.py)
```python
# 1. Search API (rate-limited, 2s between queries)
for query in GITHUB_QUERIES:
    url = f"https://api.github.com/search/repositories?q={query}&sort=updated&per_page=3"
    text = curl_get(url, headers={...})  # unauthenticated limit 60/hr
    if "items" not in data: continue
    for repo in data["items"][:3]:
        # 2. Commits API (20 commits per repo)
        commits_url = f"https://api.github.com/repos/{repo['full_name']}/commits?per_page=20"
        commits_text = curl_get(commits_url, headers={...})
        if not commits_text: continue
        for c in commits:
            author = c["commit"]["author"]["email"]
            name = c["commit"]["author"]["name"]
            if "noreply" in email or "github.com" in email: continue
            # 3. Insert if not in existing_emails, not duplicate name/email
            insert_prospect(first_name, last_name, email)
        time.sleep(0.3)
    time.sleep(2)
```

## Rate Limiting
- **GitHub unauthenticated**: 60 req/hr combined (Search + Commits).
- **Pattern**: Sleep 2s between search queries, 0.3s between commits inside a repo, 2s after each repo.
- **Max practical**: ~25 calls/hr; yields ~15-20 new prospects per full run.

## Email Quality Filters
```python
BAD_EMAILS = [
    "noreply", "no-reply", "github.com", "users.noreply.github.com",
    "qq.com", "163.com", "126.com", "sina.com", "sohu.com",
    "example.com", "email.com", "domain.com", "support@", "admin@"
]
if any(bad in email for bad in BAD_EMAILS): continue
```

## Name Parsing
```python
def parse_name(name, email):
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    if "," in name:
        last, first = name.split(",", 1)
    else:
        parts = name.split()
        if len(parts) >= 2:
            first, last = parts[0], " ".join(parts[1:])
        else:
            return None, None
    if not first or not last: return None, None
    return first.title(), last.title()
```

## Integration with Existing Workflow
- **Trigger**: Set `SOCIAL_YIELD == 0` after attempting Reddit + Twitter (or after YouTube rate limit reached).
- **Escalation**: Kick off `crypto_scout_comprehensive.py` (or equivalent GitHub pipeline) automatically via cron or orchestration tool.
- **Dedup**: Use `existing_emails` and `existing_names` sets (from DB queries) to avoid inserting duplicates across social + GitHub sources.

## Monitoring
- **Expected insert range**: 5-15 new prospects per fallback run.
- **Alert**: If inserts == 0 for two consecutive fallback cycles, check API quotas and queries.

## Session Recap (Sep 10, 2026)
- **Input**: Reddit (403), Twitter/X (200, no email), YouTube (~4 verified channels, all duplicates).
- **Fallback**: Ran `crypto_scout_run.py` (GitHub Search API) → 6 net-new prospects inserted:
  - Chris Miles <chris.miles.e@gmail.com>
  - Enoch Groot <enochgroot@protonmail.com>
  - Leonardo Cascianelli <leo@li.finance>
  - David A. Michael <sparkle@sparkleprotocol.com>
  - Roman Zeyde <roman.zeyde@satoshilabs.com>
  - Jun Luo <4catcode@gmail.com>
- **Result**: DB now 2,802 people + 2,763 emails with source='crypto-scout'.