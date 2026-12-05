# Craigslist Re-check Patterns — HTML Parsing for Status Detection

## Method
Direct HTTP GET to listing URL (from `marketplace_listings.url`), parse HTML for price and status changes.

## Rate Limiting
- **Strict**: 1 request/second minimum
- Use `requests.Session()` for connection reuse
- `time.sleep(1)` between requests
- Respect `robots.txt` (craigslist.org/robots.txt allows scraping with delays)

## Headers (from craigslist_scraper.py)
```python
HEADERS = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}
```

## Status Detection Patterns

### 1. Removed/Deleted Listing
HTML contains any of:
```html
<!-- Page title -->
<title>Posting Deleted - craigslist</title>
<title>This posting has been deleted - craigslist</title>
<title>Posting Removed - craigslist</title>

<!-- Body content -->
<div class="removed">This posting has been deleted by its author.</div>
<div class="flagged">This posting has been flagged for removal.</div>
<div class="expired">This posting has expired.</div>

<!-- Generic patterns -->
"this posting has been deleted"
"this posting has been removed"
"this posting has been flagged"
"posting has expired"
"no longer available"
```

### 2. Price Extraction
Multiple possible locations (check in order):

**A. JSON-LD structured data (most reliable)**
```html
<script type="application/ld+json">
{
  "@type": "Product",
  "offers": {
    "price": "45.00",
    "priceCurrency": "USD"
  }
}
</script>
```
Parse with `json.loads()` → `offers.price`

**B. .price element**
```html
<span class="price">$45.00</span>
```

**C. .postingtitletext + price in title**
```html
<span class="postingtitletext">Item Title <span class="price">$45</span></span>
```

**D. Meta tags**
```html
<meta property="og:price:amount" content="45.00" />
<meta property="product:price:amount" content="45.00" />
```

### 3. Best Offer Equivalent (OBO)
Craigslist has no formal "Best Offer" but sellers indicate willingness:
- Title contains: "OBO", "or best offer", "obo", "best offer"
- Body contains: "make offer", "negotiable", "will consider offers"

```python
def has_obo_indicator(html_text):
    text = html_text.lower()
    return any(phrase in text for phrase in [
        "obo", "or best offer", "best offer",
        "make offer", "negotiable", "will consider offers"
    ])
```

## Parsing Implementation Pattern

```python
import requests
from bs4 import BeautifulSoup
import json
import re

def recheck_craigslist_listing(url, session=None):
    """Re-check a single Craigslist listing for price/status changes."""
    if session is None:
        session = requests.Session()
        session.headers.update(HEADERS)
    
    try:
        resp = session.get(url, timeout=20, allow_redirects=True)
        if resp.status_code == 404:
            return {"status": "removed", "price": None, "obo": False}
        if resp.status_code != 200:
            return {"status": "error", "price": None, "obo": False}
        
        soup = BeautifulSoup(resp.text, 'lxml')
        
        # Check for removal/flagged/expired
        page_text = resp.text.lower()
        if any(phrase in page_text for phrase in [
            "this posting has been deleted",
            "this posting has been removed",
            "this posting has been flagged",
            "posting has expired",
            "no longer available"
        ]):
            return {"status": "removed", "price": None, "obo": False}
        
        # Extract price - try JSON-LD first
        price = None
        scripts = soup.select('script[type="application/ld+json"]')
        for script in scripts:
            try:
                data = json.loads(script.string)
                if data.get('@type') == 'Product':
                    offers = data.get('offers', {})
                    if isinstance(offers, list):
                        offers = offers[0]
                    price_str = offers.get('price')
                    if price_str:
                        price = float(price_str)
                        break
            except:
                pass
        
        # Fallback: .price element
        if price is None:
            price_elem = soup.select_one('.price')
            if price_elem:
                price_text = price_elem.get_text(strip=True)
                match = re.search(r'[\d,]+\.?\d*', price_text.replace(',', ''))
                if match:
                    price = float(match.group())
        
        # Fallback: meta tags
        if price is None:
            for meta in soup.select('meta[property="og:price:amount"], meta[property="product:price:amount"]'):
                content = meta.get('content')
                if content:
                    try:
                        price = float(content)
                        break
                    except:
                        pass
        
        # OBO detection
        obo = has_obo_indicator(page_text)
        
        return {
            "status": "active",
            "price": price,
            "obo": obo,
            "raw_html_sample": resp.text[:2000]  # for debugging
        }
        
    except requests.exceptions.Timeout:
        return {"status": "timeout", "price": None, "obo": False}
    except Exception as e:
        return {"status": "error", "price": None, "obo": False, "error": str(e)}
```

## Change Detection for Craigslist

| Change Type | Detection | Action |
|-------------|-----------|--------|
| Price drop | new_price < old_price * 0.95 | UPDATE marketplace_listings.price, alert if Tier 1/2 |
| Price increase | new_price > old_price * 1.05 | UPDATE marketplace_listings.price |
| Removed | status == "removed" | SET status='removed', alert |
| OBO gained | obo == True (was False) | Flag for negotiation |
| OBO lost | obo == False (was True) | Note in log |

## Batch Processing Pattern

```python
def recheck_craigslist_batch(listings, max_per_run=50):
    """Re-check multiple CL listings with rate limiting."""
    session = requests.Session()
    session.headers.update(HEADERS)
    
    results = []
    for i, listing in enumerate(listings[:max_per_run]):
        if i > 0:
            time.sleep(1)  # 1 req/sec rate limit
        result = recheck_craigslist_listing(listing['url'], session)
        result['source_id'] = listing['source_id']
        results.append(result)
    
    return results
```

## Known Craigslist URL Patterns
- Standard: `https://{city}.craigslist.org/{cat}/d/{title}/{id}.html`
- Example: `https://minneapolis.craigslist.org/sys/d/desktop-computer/7654321.html`
- Redirects: May redirect to `https://www.craigslist.org/...` — follow redirects

## Error Handling
- 404: Listing removed → status="removed"
- 301/302: Follow redirect (allow_redirects=True)
- Timeout: Mark as "timeout", retry next cycle
- Connection error: Mark as "error", retry next cycle
- Parse error: Mark as "error", log for debugging