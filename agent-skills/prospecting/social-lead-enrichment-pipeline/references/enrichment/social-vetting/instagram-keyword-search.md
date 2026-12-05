# Instagram Keyword Search — Find Profiles by Bio Keywords

Using Instagram's internal search API to find relevant profiles by keyword. Requires a valid Instagram session.

## The API

```
GET https://www.instagram.com/web/search/topsearch/?query=KEYWORD
Headers:
  User-Agent: Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36
  Cookie: <valid_ig_session_cookie>
  X-IG-App-ID: 936619743392459
  Accept: application/json
```

The `X-IG-App-ID` value `936619743392459` is Instagram's web app ID — required for the API to respond.

## Response Shape

```json
{
  "users": [
    {
      "user": {
        "username": "janesmith",
        "full_name": "Jane Smith",
        "follower_count": 5842,
        "following_count": 390,
        "biography": "Wellness coach | Former Sipology distributor",
        "is_private": false,
        "is_verified": false,
        "profile_pic_url": "...",
        "pk": "123456789"
      }
    }
  ],
  "places": [],
  "hashtags": []
}
```

Returns up to ~20 users per query. Pagination is limited — this is a topsearch, not a full index.

## Session Cookie Source

The IG daemon saves an instagrapi session to `~/.instaloader/instagrapi-session-nodeameghan.json`. The cookies from this file can be extracted:

```python
import json
session = json.load(open("~/.instaloader/instagrapi-session-nodeameghan.json"))
cookies = session.get("cookies", {})
cookie_str = "; ".join([f"{k}={v}" for k, v in cookies.items()])
```

This session goes stale when the account is rate-limited or the password changes. A fresh session requires a successful instagrapi login.

## High-Value Keywords for Oliabo

### Sipology / Dead MLM
- `sipology`
- `steeped tea`
- `ex sipology`
- `former distributor`

### Health & Wellness MLM
- `health coach` + `mlm`
- `wellness advocate`
- `essential oils` + `distributor`
- `network marketing`
- `independent consultant`

### Local Targeting (add city name)
- `health coach` + `minneapolis`
- `wellness` + `edina`
- `nutrition` + `chicago`

## Limitation: Session Required

Without a valid Instagram session, the API returns 401 Unauthorized. The `nodeameghan` account is currently rate-limited (as of June 9, 2026), so its session cookie is expired. A fresh burner account session would make this work immediately.

## Integration with Lead Pipeline

Once search results come back, each found profile can be:
1. Curled for full profile data (free, no login): `curl -sL https://www.instagram.com/USERNAME/`
2. Added to `lead_scraper.oliabo_leads` with `city='keyword_search'`, `source='instagram_keyword_<keyword>'`
3. Bio text provides instant qualification — check for MLM keywords, location, business type
4. Follower count gives scale (5K+ = influencer, 1K-5K = micro-influencer, <1K = regular)
