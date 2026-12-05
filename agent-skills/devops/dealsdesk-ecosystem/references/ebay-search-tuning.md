# eBay Search Term Extraction — Tuning Notes

## Problem

The `ebay_lookup.py` module was returning wrong prices because eBay search queries returned accessories instead of actual items:

| Item | Search Term Used | eBay Returned | Why |
|------|-----------------|---------------|-----|
| Apple Mac Pro "Trash Can" 12-Core | `Apple Mac Pro Trash Can Late 2013 12-Core 32GB 1TB` | Protective cases ($1-4) | "Trash Can" matches accessories |
| Dell Precision 7510 notebook | `Dell Precision 7510` | Chargers and parts ($6) | No "laptop" qualifier |
| Alienware with GTX 1070 | Title text | Various | "Alienware" alone returns peripherals |

## Fixes Applied

### 1. Remove "Trash Can" from Mac Pro searches
```python
clean = re.sub(r'\b[Tt]rash\s*[Cc]an\b', '', clean)
```
This causes the search to default to the model-specific handler:
```python
terms.append("Apple Mac Pro Late 2013 desktop computer")
```
Result: eBay now returns $80-192 (actual computer prices) instead of $1-4 (accessories).

### 2. Append "laptop" or "computer" after model numbers
Dell model numbers without context return cheap parts. Fixed by detecting form factor:
```python
is_laptop = bool(re.search(r'(laptop|notebook|mobile|touchscreen)', clean, re.IGNORECASE))
suffix = " laptop" if is_laptop else " desktop"
terms.append(f"{model}{suffix} computer")
terms.append(f"{model}{suffix}")
```
Result: "Dell Precision 7510 laptop computer" returns $30-96 instead of $6.

### 3. Exclude ThinkPad accessories
ThinkPad searches return cases, chargers, batteries:
```python
if not re.search(r'(case|cover|charger|adapter|battery|keyboard|screen|docking)', clean, re.IGNORECASE):
    terms.append(f"{model} laptop used")
```

### 4. Skip GPU searches below $30 price anchor
```python
if price and price >= 30:
    terms.append(f"{gpu} graphics card used")
```
Items under $30 with GPU names are cables or adapters, not actual cards.

## Search Term Priority

The `extract_search_terms()` function tries up to 3 search terms in this priority:

1. **Model-specific terms** (most reliable): Mac Pro Late 2013, Dell Precision 7510 laptop, RTX 4060 graphics card
2. **General category + price**: If model didn't match, falls back to cleaned title + "used"
3. **Ultimate fallback**: "computer used" for anything unidentifiable

## eBay Data Quality by Item Type

| Type | Search Accuracy | eBay Range (examples) | Confidence |
|------|----------------|----------------------|------------|
| Mac Pro 2013 cylinder | Good after "Trash Can" removal | $80-192 | HIGH |
| Dell Precision laptop | Good with "laptop" suffix | $30-104 | HIGH |
| ThinkPad laptop | Good with accessory exclusion | $80-250 | HIGH |
| GPU (RTX/GTX) | Good over $30 | $280-305 (RTX 4060) | HIGH |
| Complete custom PC | Poor — too varied | Usually wrong | LOW |
| Monitor | Poor — generic model names | Usually wrong | LOW |

## Cache Behavior

eBay results are cached in SQLite at `/home/agents/workspace/dealsdesk/ebay_cache.db` with a 24-hour TTL. To force a refresh:
```bash
rm -f /home/agents/workspace/dealsdesk/ebay_cache.db
```

## eBay Blocks — PicClick Fallback (Aug 2026)

When eBay.com blocks direct scraping (HTTP 403 on curl/httpx/cloudscraper), use **PicClick.com** as an aggregator fallback. PicClick mirrors active eBay BIN listings and returns real prices with seller names.

**Pattern:**
```bash
curl -s "https://picclick.com/?q=Z390+ATX+motherboard" | grep -oP '\\$[0-9,]+\\.[0-9]{2}' | sort -n
```

**Caveats:**
- Shows active BIN listings only, NOT completed/sold prices
- Subtract 10-20% from PicClick prices to estimate actual sold prices
- Listing quality varies — some "for parts" boards show at $29-39 alongside working ones at $70+
- Good for price discovery when eBay's API and web scraping are both blocked

**Verified working:** Aug 1, 2026 — returned 95+ Z390 listings and 94+ 32GB DDR4 UDIMM listings with accurate pricing.

## Future Improvements

- Buy-in items under $500 which may be incomplete or untested. The grader notes flag these, but eBay search should also detect "NO RAM/NO SSD/NO GPU" patterns.
- Use the eBay 'sold items' endpoint (requires additional API scope) for actual sold prices vs current listings.
- Add a "verified" flag when the same model is found on eBay at a higher price AND sold recently.
- Normalize Craigslist titles before searching: "Mac pro Late 2013 6-Core 64 GB ram FirePro" -> "Apple Mac Pro Late 2013 desktop computer"
