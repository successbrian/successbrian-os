# E-commerce Search Patterns for Hardware Research

## Amazon Accessibility Tree Parsing (Python)

After browser_navigate to Amazon search URL, get snapshot content and parse with regex.

## Amazon Search URL Patterns
- Mini PC: https://www.amazon.com/s?k=QUERY&rh=n%3A541966
- Page 2: append &page=2

## eBay Search URL Patterns
- Basic: https://www.ebay.com/sch/i.html?_nkw=QUERY&_sacat=0

## Known web_search Failures
web_search returns garbage for hardware queries (cars, Wikipedia, etc). Always navigate directly to platform URLs.

## Platform Notes
Amazon: Product data in accessibility tree. Prices may appear twice. RAM sometimes shown as dash.
eBay: Inconsistent bot detection. Filter data available when listings blocked.
jawa.gg: Most listings gaming PCs; use server/workstation in query.