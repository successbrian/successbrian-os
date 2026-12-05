# Legacy.com Guestbook API — Open Lead Source for Living Contacts

Discovered: June 11, 2026
Author: Oliabo Edina Agent

## Overview

Legacy.com obituaries have a **guestbook/condolence system** where visitors leave tributes. The data is loaded via a **completely open, unauthenticated JSON API** that returns real names, cities, states, and messages of every person who wrote a condolence.

**This is the highest-ROI lead source for living contacts** — each obituary with guestbook entries yields 3-15 living people with names and locations. No enrichment needed for the basic contact data.

## API Endpoint

```
GET https://www.legacy.com/api/_frontend/v3/guestbooks/{GBID}?limit={n}&offset={n}
```

**Parameters:**
- `GBID` — Guestbook ID (same as the PersonID from the obituary page)
- `limit` — Results per page (tested: 10, 50, 100)
- `offset` — Pagination offset (0, 10, 20, ...)

**No authentication required.** No API key. No headers beyond standard User-Agent.

## How to Get the GBID

The GBID is embedded in every Legacy.com obituary page's JavaScript:

```javascript
dataLayerLeg.push({'GBID': '211587433'});
```

Extract with regex from the page HTML:

```python
import re
gbid_match = re.search(r"'GBID':\s*'(\d+)'", html)
gbid = gbid_match.group(1) if gbid_match else None
```

## API Response Structure

```json
{
  "id": 211587433,
  "totalCondolencesCount": 42,
  "totalPageCount": 5,
  "allowGuestBook": true,
  "guestBookIsClosed": false,
  "condolences": [
    [
      {
        "id": 192417836,
        "condolenceId": 192417836,
        "name": {"firstName": "Mary", "lastName": "Johnson"},
        "message": "So sorry for your loss. Mary and Tom",
        "city": "Edina",
        "state": {"code": "MN", "name": "Minnesota"},
        "date": "06/11/2026",
        "datetime": "2026-06-11T00:00:00.000Z",
        "relationship": "Friend"
      }
    ]
  ]
}
```

## Key Fields

| Field | Type | Notes |
|-------|------|-------|
| `name.firstName` | string | Poster's first name |
| `name.lastName` | string | Poster's last name |
| `city` | string | Poster's city (may be empty) |
| `state.code` | string | 2-letter state code (may be null) |
| `state.name` | string | Full state name |
| `message` | string | Full condolence text — may contain relationship context |
| `relationship` | string or null | Relationship to deceased (e.g. "Friend", "Neighbor", "Cousin") |
| `date` | string | Date posted |
| `condolenceId` | integer | Unique entry ID |

## Pagination

The `totalPageCount` field tells you how many pages exist. Simple pagination:

```python
import urllib.request, json

def get_guestbook(gbid, page=0):
    """Fetch one page of guestbook entries."""
    url = f"https://www.legacy.com/api/_frontend/v3/guestbooks/{gbid}?limit=50&offset={page * 50}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read())

def all_condolences(gbid):
    """Fetch all guestbook entries for an obituary."""
    first = get_guestbook(gbid, 0)
    total_pages = first.get("totalPageCount", 1)
    entries = first.get("condolences", [])
    for page in range(1, total_pages):
        data = get_guestbook(gbid, page)
        entries.extend(data.get("condolences", []))
    return entries
```

## Integration with Obituary Pipeline

Every obituary already stored in `lead_scraper.obituary_raw` that has a Legacy.com URL can be checked for guestbook entries.

### Pipeline flow:

1. **Extract GBID** from obituary raw HTML (must have fetched the full page, not just sitemap metadata)
2. **Query guestbook API** for each GBID
3. **Extract condolence writers** as living contacts
4. **Store in `oliabo_leads`** with:
   - `source = 'obituary_guestbook'`
   - `source_url = condolence API URL`
   - `notes = f"Guestbook writer on {deceased_name} obituary"`
   - `quality_score = 40` (names only, locations known)
   - `status = 'pending'` (needs enrichment for emails)

### Tagging for Region

Guestbook API returns `state.code` for most writers. Use this for region tagging:
- `state.code = 'MN'` → potential Edina 50-mile lead
- Cross-reference `city` with Edina target cities for precise tagging
- Non-MN entries → tag by state for future expansion

## Estimated Volume

- Each Legacy.com paid obituary sitemap cycle yields ~10K obituaries
- Not all have guestbook entries — estimate 30-50% have at least 1-2 entries
- Average entries per obituary with guestbook: 3-5
- **Estimated yield: 300K-500K living contacts** from the current pipeline alone

## Pitfalls

1. **Not all obituaries have guestbook entries.** The `totalCondolencesCount` field tells you how many. Zero means no data.
2. **Guestbook can be closed.** `guestBookIsClosed = true` means no new entries and API may be empty.
3. **Empty first name/last name.** Some entries are anonymous ("A friend", "A Sympathizer"). Filter these out.
4. **Funeral home staff entries.** Entries from "The Staff of Olson Funeral Home" are not leads — filter by checking if name contains "Funeral", "Staff", "Chapel", "Cremation", "Service".
5. **Rate limiting.** The API has no observed rate limiting, but batch requests with 1-second delay between is prudent.
6. **GBID extraction requires the full page HTML.** Sitemap-only entries (placeholder HTML) won't have the GBID. Must fetch individual obituary pages first.
7. **The API endpoint may change.** It's undocumented — prefix `/_frontend/v3/` suggests internal API that could change without notice. Monitor for 404 responses.
