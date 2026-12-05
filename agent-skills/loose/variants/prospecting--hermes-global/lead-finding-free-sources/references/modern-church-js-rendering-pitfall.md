# Modern Church Websites — JS-Rendered Staff Pages (Jul 13, 2026 Discovery)

**Many church staff pages now use JS-rendered themes that block curl-based extraction.** The mailto-split and WPBakery article-block techniques still work on sites using those CMS patterns, but an increasing number of churches have migrated to themes that serve CSS/JS shells and load staff data dynamically.

## CMS/Theme Detection Signals

| CMS/Theme | Detection Signal | Extraction Status | Workaround |
|-----------|-----------------|-------------------|------------|
| **Divi** (WordPress) | CSS classes `et_pb_`, `et-l`, Cloudflare `__cf_email__` obfuscation | ❌ Curl returns CSS/JS shell with no mailto links. Staff data loaded dynamically. | Browser tool required, or check `<script>` JSON hydration chunks |
| **Cloudflare Email Protection** | `__cf_email__` data-cfemail attribute | ❌ Email addresses are Cloudflare-encrypted in HTML. Curl cannot decode. | Browser tool renders the decoded email. Or use `/cdn-cgi/l/email-protection` |
| **Squarespace** | `static1.squarespace.com`, `squarespace:website` JSON-LD | ⚠️ Partially works — staff names visible in `<h3>` but emails in separate DOM subtrees | mailto-split finds emails but can't reliably match name to email |
| **Next.js / React** | `__NEXT_DATA__` or `self.__next_f.push(...)` | ⚠️ Works if data in hydration chunks | Extract from `__NEXT_DATA__` JSON or `self.__next_f` regex |
| **WPBakery** | `<article class="our-team">`, `vc_icon_element-link` | ✅ Reliable — block-per-staff structure | article-class-split technique (highly recommended) |
| **Simple static HTML** | No JS framework, plain HTML | ✅ Most reliable | Simple regex or HTML parsing |

## Pre-Scan Script

Always pre-scan before investing time in a staff page:

```bash
URL="https://examplechurch.org/staff"

# Check page size (large = likely JS shell)
curl -sL -A "Mozilla/5.0" "$URL" | wc -c

# Count mailto links (0 = JS-rendered or Cloudflare-protected)
curl -sL -A "Mozilla/5.0" "$URL" | grep -coP 'mailto:[^"'"'"'&\? ]+'

# Check for WPBakery article blocks (best-case)
curl -sL -A "Mozilla/5.0" "$URL" | grep -coP '<article class="our-team">'

# Check for Divi theme (bad for curl)
curl -sL -A "Mozilla/5.0" "$URL" | grep -coP 'et_pb_'

# Check for Cloudflare email protection
curl -sL -A "Mozilla/5.0" "$URL" | grep -coP '__cf_email__'
```

## Rule of Thumb

If `< 10 mailto links found` and `> 200KB total page size`, the page is likely JS-rendered with staff data loaded dynamically. Skip and check the next source rather than building a complex browser-based extraction.

## Tested URLs (Nashville, Jul 13, 2026)

| Church | URL | Size | Mailto Count | Verdict |
|--------|-----|:----:|:------------:|:-------:|
| Woodmont Christian | woodmontchristian.org/staff | ~150KB | 23 | ✅ WPBakery — works |
| Cross Point Church | crosspoint.tv/staff | ~211KB | 0 | ❌ Divi + Cloudflare — no extraction |
| Forest Hills Baptist | foresthillsbaptist.com/about/staff/ | ~54KB | 0 | ❌ WordPress + Cloudflare — no extraction |
| Brentwood Baptist | brentwoodbaptist.com/leaders-and-team | ~50KB | 0 | ❌ JS shell — no extraction |
| St George's | stgeorgesnashville.org/staff | ~74KB | 0 | ❌ JS shell — no extraction |
| Belle Meade UMC | bellemeadeumc.org/staff | ~130KB | 0 | ❌ Divi + Cloudflare — no extraction |
| Bellevue Christian | bellevuechristian.com/staff | ~93KB | 0 | ❌ Squarespace (Bellevue NE, not Nashville) |
