# eBay Browse API Item Detail — Usage Notes

## Endpoint
```
GET https://api.ebay.com/buy/browse/v1/item/{itemId}
```

## Authentication
- OAuth 2.0 Client Credentials grant
- Reuse `ebay_client.get_access_token()` from existing codebase
- Token cached for ~2 hours (7200s expiry - 60s margin)

## Headers Required
```
Authorization: Bearer {access_token}
X-EBAY-C-MARKETPLACE-ID: EBAY_US
Accept: application/json
```

## Key Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `itemId` | string | eBay item ID (matches source_id middle segment) |
| `title` | string | Listing title |
| `price.value` | string | Current price as string (e.g. "49.99") |
| `price.currency` | string | Currency code ("USD") |
| `condition` | string | Condition: "NEW", "USED_EXCELLENT", "USED_VERY_GOOD", "USED_GOOD", "USED_ACCEPTABLE", "FOR_PARTS_OR_NOT_WORKING" |
| `itemEndDate` | string (ISO 8601) | When auction/listing ends. Compare to NOW(). |
| `buyingOptions` | array[string] | Options: "FIXED_PRICE", "AUCTION", "BEST_OFFER", "CLASSIFIED" |
| `seller.username` | string | Seller username |
| `seller.feedbackPercentage` | string | Feedback % (e.g. "99.5") |
| `seller.feedbackScore` | integer | Total feedback count |
| `itemWebUrl` | string | Direct listing URL |
| `itemLocation` | object | `{city, stateOrProvince, country}` |
| `estimatedAvailabilities` | array | Availability info |

## Source ID Format
`marketplace_listings.source_id` for eBay: `v1|{itemId}|{variation}`

Examples:
- `v1|287492712203|0` → itemId = `287492712203`, variation = `0` (no variation)
- `v1|167862020327|0` → itemId = `167862020327`

**Parse logic**: Split on `|`, take index 1.

## Rate Limits
- Browse API: 5000 calls/day per app (standard)
- Item detail: counts toward daily quota
- Burst: reasonable but respect 429 responses

## Error Handling
- 401: Token expired → force refresh via `get_access_token(force_refresh=True)`
- 404: Item not found (ended/removed) → treat as "ended"
- 429: Rate limited → exponential backoff, retry after `Retry-After` header
- 5xx: eBay internal error → retry with backoff

## Integration with Existing Code
```python
from ebay_client import get_access_token
import urllib.request, json, ssl

def get_item_detail(item_id):
    token = get_access_token()
    if not token:
        return None
    url = f"https://api.ebay.com/buy/browse/v1/item/{item_id}"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "X-EBAY-C-MARKETPLACE-ID": "EBAY_US",
        "Accept": "application/json"
    })
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        if e.code == 401:
            token = get_access_token(force_refresh=True)
            # retry once
        elif e.code == 404:
            return {"not_found": True}
        return None
```

## Best Offer Detection
```python
def has_best_offer(item_detail):
    buying_options = item_detail.get("buyingOptions", [])
    return "BEST_OFFER" in buying_options
```

## Ended Detection
```python
from datetime import datetime, timezone

def is_ended(item_detail):
    end_date_str = item_detail.get("itemEndDate")
    if not end_date_str:
        return False
    try:
        end_dt = datetime.fromisoformat(end_date_str.replace("Z", "+00:00"))
        return end_dt < datetime.now(timezone.utc)
    except (ValueError, TypeError):
        return False
```

## Price Extraction
```python
def extract_price(item_detail):
    price_obj = item_detail.get("price", {})
    try:
        return float(price_obj.get("value", 0)), price_obj.get("currency", "USD")
    except (ValueError, TypeError):
        return None, None
```