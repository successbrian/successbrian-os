# Squarespace & Booking Platform JSON Data Extraction

Discovered during Atlanta search cycle (Jul 13, 2026). Two distinct structured JSON patterns found on Squarespace and similar booking platforms that store full person/business contact data.

## Pattern A: `window.__PRELOAD_DATA__` (Booking/SaaS Sites)

Many all-in-one booking/SaaS platforms (Bookeo-style, restaurant/fitness booking sites) embed the **entire site configuration** — including the business owner's name, email, phone, address, social links, hours, and payment details — in a single JavaScript variable.

### What It Contains

```javascript
window.__PRELOAD_DATA__ = {
  "contact": {
    "email": "businessowner@gmail.com",
    "whatsapp_number": "+1678XXX5465",
    "whatsapp_number_international": "+1 678-XXX-5465"
  },
  "name": "Business Name, LLC",
  "address": {
    "city": "Atlanta",
    "state": "Georgia",
    "postal_code": "30349",
    "coordinates": {"coordinates": [-84.58, 33.66]}
  },
  "employees_count": "1",
  "seo": {
    "description": "...",
    "meta_title": "Business Name | Health Coaching | Atlanta"
  },
  "payment_methods": [{...}],  // includes PayPal merchant email
  "social_share_links": {
    "facebook": {"to": "https://www.facebook.com/..."},
    "twitter": {"to": "..."}
  }
}
```

### Extraction Pattern

```bash
# Extract all JSON from the __PRELOAD_DATA__ variable
curl -s -A "Mozilla/5.0" "https://targetsite.com/" | \
  grep -oP '__PRELOAD_DATA__\s*=\s*\K\{[^;]+\}' | \
  python3 -c "import sys,json; d=json.loads(sys.stdin.read()); \
    print('Name:', d.get('name','')); \
    print('Email:', d.get('contact',{}).get('email','')); \
    print('Phone:', d.get('contact',{}).get('whatsapp_number_international','')); \
    print('City:', d.get('address',{}).get('city','')); \
    print('State:', d.get('address',{}).get('state','')); \
    print('Employees:', d.get('employees_count',''))"
```

### Finding the Owner's Full Name

The `__PRELOAD_DATA__` JSON often contains the business name but NOT the owner's full name directly. Look for:

1. **Email local part as first name**: `wfcconsulting50@gmail.com` → business initial "wfc" but the `wanda@wfcconsulting.us` mailto link reveals "Wanda"
2. **"About Us" collection cards**: The `/about-us/` page has a `bobs` (business object blocks) widget with staff cards, each with a `details_url` like `/about-us/dr-wanda-carter-calhoun-6467904`
3. **URL path naming**: Staff detail URLs contain the full name in the path

**Proven:** WFC Consulting (wfcconsulting.us) had full contact data in `__PRELOAD_DATA__` but owner name was found via the about-us collection card URL pattern: `/about-us/dr-wanda-carter-calhoun-6467904`.

### Python Extraction

```python
import re, json

html = fetch_page("https://targetsite.com/about-us/")
m = re.search(r'__PRELOAD_DATA__\s*=\s*(\{.+?\});', html, re.DOTALL)
if m:
    data = json.loads(m.group(1))
    contact = data.get("contact", {})
    email = contact.get("email", "")
    phone = contact.get("whatsapp_number_international", "")
    city = data.get("address", {}).get("city", "")
    state = data.get("address", {}).get("state", "")
    business_name = data.get("name", "")

# For staff names, look in the about-us collection
staff_blocks = re.findall(
    r'wanda-carter-calhoun-(\d+)[^>]*>([^<]+)',
    html
)
```

## Pattern B: `Static.SQUARESPACE_CONTEXT` (Squarespace Sites)

Squarespace sites embed site metadata in a `Static.SQUARESPACE_CONTEXT` JavaScript object. This contains the **site title** (often the owner's name), **social accounts** (Instagram, LinkedIn, TikTok, Facebook, YouTube, Pinterest), **site URL**, and **logo image**.

### What It Contains

```javascript
Static.SQUARESPACE_CONTEXT = {
  "website": {
    "siteTitle": "Tori McGee Holistic REALTOR",  // ← owner name!
    "fullSiteTitle": "Tori McGee Holistic REALTOR | Atlanta Georgia Real Estate",
    "identifier": "atlanta-holistic-realtor1",
    "primaryDomain": "www.atlantaholisticrealtor.com",
    "socialAccounts": [
      {"serviceId": 60, "serviceName": "facebook-unauth", 
       "profileUrl": "https://www.facebook.com/theholistichomeexpert"},
      {"serviceId": 64, "serviceName": "instagram-unauth",
       "profileUrl": "https://www.instagram.com/holistichomeexpert/"},
      {"serviceId": 82, "serviceName": "tiktok-unauth",
       "profileUrl": "https://www.tiktok.com/@holistic_realtor"},
      {"serviceId": 65, "serviceName": "linkedin-unauth",
       "profileUrl": "https://www.linkedin.com/in/holistichomeexpert/"}
    ]
  }
}
```

### Extraction Pattern

```bash
# Extract site owner name and social links
curl -s -A "Mozilla/5.0" "https://targetsite.com/" | \
  grep -oP 'siteTitle["\s:]+[^"]+["]' | head -3

# Extract social profile URLs  
curl -s -A "Mozilla/5.0" "https://targetsite.com/" | \
  grep -oP 'profileUrl["\s:]+"[^"]+"' | sort -u
```

### Python Extraction

```python
import re, json

html = fetch_page("https://targetsite.com/")
m = re.search(r'Static\.SQUARESPACE_CONTEXT\s*=\s*(\{.+?\});', html, re.DOTALL)
if m:
    ctx = json.loads(m.group(1))
    site = ctx.get("website", {})
    owner_name = site.get("siteTitle", "")       # "Tori McGee Holistic REALTOR"
    full_title = site.get("fullSiteTitle", "")    # "Tori McGee Holistic REALTOR | Atlanta..."
    domain = site.get("primaryDomain", "")
    
    social = site.get("socialAccounts", [])
    for acct in social:
        platform = acct.get("serviceName", "").replace("-unauth", "")
        url = acct.get("profileUrl", "")
        print(f"{platform}: {url}")
```

### Extracting Email

The email is NOT in `Static.SQUARESPACE_CONTEXT` — it's in a mailto link elsewhere on the page. Use the `mailto:` extraction pattern:

```python
emails = re.findall(r'mailto:([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', html)
```

Squarespace often renders mailto links in a footer button or contact section, so check all pages, not just the homepage.

**Proven:** atlantaholisticrealtor.com → Tori McGee, email HolisticHomeExpert@gmail.com, 4 social platforms.

## When to Use These Patterns

| Pattern | Platform | Best For | What You Get |
|---------|----------|----------|-------------|
| `__PRELOAD_DATA__` | Booking/SaaS (Bookeo, similar) | Health coaches, fitness trainers, consultants | Full contact info + business details |
| `Static.SQUARESPACE_CONTEXT` | Squarespace | All Squarespace sites | Owner name, social links, site URL |

Try both patterns on ANY site that looks like a personal/business page for a health/wellness professional, especially if the mailto approach yields zero results.

## Pitfalls

1. **`__PRELOAD_DATA__` may span multiple lines** — use `re.DOTALL` flag in Python or strip newlines before grepping
2. **JSON keys may be present but empty** — check that values are non-empty before using
3. **Squarespace site titles** may include business descriptors like "Holistic REALTOR" or "LLC" — split on common separators (`|`, `—`, `-`) to isolate the person's name
4. **Emails are NOT in either JSON pattern** — must extract separately via mailto links
5. **Phone numbers in `__PRELOAD_DATA__`** may be masked/truncated (e.g. `"+167****5465"`) — use the `whatsapp_number_international` field which is often unmasked
