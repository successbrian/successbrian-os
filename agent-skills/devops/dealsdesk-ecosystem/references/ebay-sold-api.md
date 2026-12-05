# eBay Sold API Integration Pattern

## Current State (July 11, 2026) — NOW LIVE

The eBay lookup module is built, tested, and running in production. Both the bus report and flip engine query real eBay listing prices for each item in their top picks. Results are cached in SQLite with 24h TTL so API quota isn't burned on repeat lookups.

**Live files:**
- `/home/agents/workspace/dealsdesk/ebay_lookup.py` — the lookup module (importable by any agent)
- `/home/agents/workspace/dealsdesk/ebay_cache.db` — SQLite cache (shared between scripts)
- Both `bus_report.py` and `flip_engine.py` import and use `ebay_lookup.lookup_price()`

## Credentials

**File:** `/home/unified_people_pipeline/secrets/ebay_prod.json`

```json
{
    "environment": "production",
    "app_name": "ai-profits-2026",
    "client_id": "BrianLat-aiprofit-PRD-...",
    "client_secret": "PRD-...",
    "oauth_url": "https://api.ebay.com/identity/v1/oauth2/token",
    "browse_api_url": "https://api.ebay.com/buy/browse/v1",
    "scope": "https://api.ebay.com/oauth/api_scope"
}
```

## OAuth Flow (tested, working July 11 2026)

```python
import json, urllib.request, base64

creds = json.load(open('/home/unified_people_pipeline/secrets/ebay_prod.json'))
auth_str = base64.b64encode(f'{creds["client_id"]}:{creds["client_secret"]}'.encode()).decode()
req = urllib.request.Request(
    creds['oauth_url'],
    data=b'grant_type=client_credentials&scope=https://api.ebay.com/oauth/api_scope',
    headers={
        'Authorization': f'Basic {auth_str}',
        'Content-Type': 'application/x-www-form-urlencoded'
    },
    method='POST'
)
resp = urllib.request.urlopen(req, timeout=10)
data = json.loads(resp.read())
token = data['access_token']  # Bearer token, expires_in=7200s
```

## Search for Current Listing Prices

```python
url = creds['browse_api_url'] + '/item_summary/search?q=Mac+Pro+Late+2013&limit=5'
sreq = urllib.request.Request(
    url,
    headers={
        'Authorization': f'Bearer {token}',
        'X-EBAY-C-MARKETPLACE-ID': 'EBAY_US'
    }
)
sresp = urllib.request.urlopen(sreq, timeout=10)
items = json.loads(sresp.read())
for item in items.get('itemSummaries', []):
    p = item.get('price', {})
    print(f'  ${p.get("value","?")} | {item.get("title","?")[:60]}')
```

**Result (Mac Pro Trash Can, July 11):** $115-289 real listing prices vs $1,200 in the `market_value` column.

## Market Value Discrepancy (Confirmed)

| Item | Craigslist Price | DB `market_value` | Real eBay Range | Grader Notes Say |
|------|:-:|:-:|:-:|:-:|
| Mac Pro 2013 6-Core | $180 | $1,200 | $115-289 | "pattern_match" |
| Mac Pro 2013 12-Core | $250 | $1,200 | $115-289 | ~$250 |
| Alienware R7 + GTX 1070 | $549 | $1,300 | ~$350-400 | ~$350 |
| Dell Precision 7510 | $275 | $960 | ~$180 | ~$180 |

## Search Term Extraction (Critical for Accuracy)

The `ebay_lookup.extract_search_terms()` function is the bridge between messy Craigslist titles and reliable eBay searches. Key rules discovered:

- **Remove "Trash Can"** from Mac Pro searches — this returns $5 protective cases, not computers
- **Extract model numbers** first (Dell Precision 7510, ThinkPad P15) — these give the most accurate results
- **Detect GPUs** by pattern (RTX 3060, GTX 1070) — searches for just the card
- **Fallback to cleaned title** — first 60 chars without location/price noise
- **Ultimate fallback** — "computer used" for anything unidentifiable

The function tries up to 3 search terms in order of specificity. Each result is cached by search key, so the first run populates the cache and subsequent runs are instant.

## Integration Points

### 1. Bus Report (`bus_report.py`)
Enriches top 8 listings BEFORE display loop. Shows `DB: $X | eBay: $Y-$Z (avg $W)` in both console output and knowledge_bridge delivery. Items without eBay data show "NO DATA" and fall back to DB values.

### 2. Flip Engine (`flip_engine.py`)
Same enrichment pattern for top 5 listings. KB delivery includes eBay range alongside DB value.

### 3. Dollar Reconciliation (`dollar_reconciliation.py` — Meghan's script)
Has an API integration roadmap section. The eBay Browse API hook in `dollar_reconciliation.py` should use the same `ebay_lookup` module to verify claimed vs sold prices.

### 4. Any agent can import it
```python
import sys
sys.path.insert(0, "/home/agents/workspace/dealsdesk")
import ebay_lookup
result = ebay_lookup.lookup_price("Dell Precision 7520 laptop", 199)
# Returns: {min: 80, max: 192, avg: 142, samples: 8, confidence: "high"}
```

## Design Decisions

- **Rate limits:** SQLite cache with 24h TTL. ~1 sec per API call with 500ms rate limiting. 8 lookups ≈ 12 seconds for a full bus report.
- **Confidence system:** HIGH (5+ samples), MEDIUM (2-4), LOW (1), None (0). Only show data when confidence exists.
- **Cache durability:** SQLite survives restarts. Shared between bus report and flip engine so first run of the day hits API, subsequent runs use cache.
- **Token management:** OAuth token cached in `/tmp/ebay_oauth_token.json` with 5-minute safety margin. Auto-refreshes when expired.
- **Error handling:** API timeouts, HTTP 429 (rate limit), and failed searches all return empty results gracefully — never crash the report.

## Known Issues

- **eBay returns accessories for generic searches.** "Apple Mac Pro" without model specificity returns cases, cables, and stands alongside actual computers. The search term extraction needs continuous tuning.
- **Sold vs listed.** The Browse API returns *currently listed* items, not *sold* items. True sold data requires a different eBay API endpoint. For now, comparing Craigslist asking price to eBay *listed* prices is conservative — it tells you if the CL price is below what sellers are currently asking.
- **Cost.** API calls are free for the first ~500/month with the existing eBay developer account.
- **Model normalization.** Craigslist titles are inconsistent. "Mac pro Late 2013 6-Core 64 GB ram FirePro dual d500" needs to become "Apple Mac Pro Late 2013" for optimal eBay results.
