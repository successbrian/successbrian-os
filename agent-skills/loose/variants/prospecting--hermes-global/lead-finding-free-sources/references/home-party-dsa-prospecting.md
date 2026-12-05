# Home Party & Direct Sales Consultant Prospecting

MLM/direct sales consultants are warm leads for Oliabo opportunity nights — they already sell via parties and understand the model.

## Categories to Target

| Company | Category | Consultant Title | Notes |
|---------|----------|-----------------|-------|
| Tupperware | Kitchen/Storage | Independent Consultant | Oldest MLM — wide age range |
| Pampered Chef | Kitchen/Gadgets | Independent Consultant | Similar demo to Tupperware |
| Scentsy | Fragrance/Wax | Independent Consultant | Huge consultant base |
| Norwex | Cleaning/Microfiber | Independent Sales Consultant | Strong wellness angle |
| Mary Kay | Skincare/Cosmetics | Independent Beauty Consultant | Iconic, huge network |
| Avon | Cosmetics | Representative | Declining but still active |
| Arbonne | Vegan Skincare/Nutrition | Independent Consultant | Direct wellness overlap with Oliabo |
| Rodan + Fields | Skincare | Independent Consultant | Premium pricing |
| Beachbody/BODi | Fitness/Nutrition | Coach | Strong wellness overlap |
| Color Street | Nails | Independent Stylist | Pure party-plan model |
| Pure Romance | Intimate Care | Consultant | Party model |
| PartyLite | Candles/Home Decor | Independent Consultant | Classic party plan |
| Stella & Dot | Jewelry/Accessories | Stylist | Party model |
| Paparazzi | Jewelry | Independent Consultant | Very low entry cost |

## Search Approaches (by effectiveness)

### 1. Consultant Locator Pages (BEST — real names, real people)

Many MLM companies have "Find a Consultant" pages on their websites. These usually work by ZIP code or city.

**Known locator URLs to check:**
- Tupperware.com/consultant-locator/
- PamperedChef.com — "Find a Consultant"
- Scentsy.com — "Find a Consultant"
- Norwex.com — "Find a Consultant"
- MaryKay.com — "Find a Beauty Consultant"
- Arbonne.com — "Find a Consultant"

**Problem:** Most require a real browser (Cloudflare, JS rendering, CAPTCHA) — automated curl fails.

### 2. Name-Based Web Searches (MEDIUM)

Search patterns that sometimes return individual consultant names:
```
"Tupperware" "Minnesota" consultant OR director OR manager
"Pampered Chef" "Minnesota" consultant OR independent
"Scentsy" "Minnesota" consultant OR independent
"Butterfly" Norwex consultant
```

**SearXNG limitation:** Bing engine returns mostly national brand pages, Wikipedia, and e-commerce — NOT local individual consultants. Expect <10% useful results.

### 3. Consultant Blog/Website Discovery (MEDIUM)

Many consultants run personal blogs or have landing pages:
- succeedandshine.com (Norwex — Kris Holbrook)
- theskillfulcook.com (Tupperware — Patty Dooley mentioned in sitemap)
- Blogspot/WordPress sites with MLM content

**Pattern:** Search for `"[company] consultant" "[city]" "[blog/platform]"`

### 4. LinkedIn (LOW without premium)

LinkedIn profiles often list MLM companies under "Experience." SearXNG can find some public LinkedIn profiles but not local-filtered ones.

**Search pattern:**
```
site:linkedin.com "Tupperware" "Minneapolis" OR "Edina"
site:linkedin.com "Independent Consultant" "Norwex" "Minnesota"
```

### 5. Social Media (LOW — login walls)

Facebook groups for MLM consultants, Instagram consultant profiles. Both require login.

**Note:** If you have FB credentials (via Altair/Meghan), search Facebook Groups:
- "Tupperware Consultants USA/CAN"
- "[Company] Consultants Minnesota"
- "Direct Sales Minnesota"

### 6. Local News / Business Press

Edina Magazine, Sun Sailor, Edina Patch occasionally feature local business owners and entrepreneurs — many of whom are in direct sales or have networker personalities. Check:
- patch.com/minnesota/edina/ (business section, calendar)
- edinamag.com (wellness section, business features)
- hometownsource.com/sun_sailor (Edina coverage)

## Known Individual Leads (from session history)

| Name | Company | Contact | Where Found |
|------|---------|---------|-------------|
| Kris Holbrook (Carlson) | Norwex — top #1 US leader | krisecochick@gmail.com, 919-413-1035 | succeedandshine.com |
| Patty Dooley | Tupperware Consultant | Unknown | theskillfulcook.com sitemap |
| Vernae Larsen | Pampered Chef Consultant | Spicer, MN (rural) | cybo.com listing |

## Browser Tool Limitations

The Hermes browser tool times out (60s) on:
- Tupperware consultant locator
- Patch.com calendar
- Edina Magazine

**Workaround:** None available within automated tooling. These sites require manual browsing or a headless browser session with proper cookies.

## Summary

For Edina-specific home party / DSA prospecting:
- SearXNG is unreliable for local person-level discovery — engine returns national results
- CSV-based directory scraping is the highest yield (we have 5,226 untouched leads in DB)
- Browser-based locator pages (Tupperware, Pampered Chef) need manual human browsing
- Highest value: cross-reference existing DB leads for MLM company keywords in their bios
