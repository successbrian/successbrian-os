# Fresno Business Owner Discovery — Session Patterns (2026-09-09)

## Tool Fallback Chain
When `web_extract` is search-only (ddgs backend) AND `browser_navigate` fails (Chromium timeout/missing):
1. `web_extract` → search-only → try `browser_navigate` + `browser_snapshot`
2. `browser_navigate` → timeouts → fall back to `web_search` snippets
3. Snippet-only evidence: mark `phone: null, email: null`, flag as unverified on-page

## Search Query Patterns That Return Named Individuals
- `"owner" + "LinkedIn" + [business type] + [city]` (e.g., "Fresno gym owner LinkedIn")
- `"co-owner" OR "owner" + [business name]` for named-operator pages
- News article queries: `"fresno" + "gym owner" + "reopens"` or similar action verbs
- Realtor queries: `"Fresno realtor" + "small business owner"` (Alignable/RocketReach profiles)
- Event planners: `"Fresno event planner" + "business owner" + LinkedIn`

## Evidence Quality Levels
| Level | Source | Use |
|-------|--------|-----|
| A | Direct practitioner page with name + role + city | Include with confidence |
| B | LinkedIn profile with title + location | Include, phone/email null |
| C | News article naming owner + business | Include, verify city matches metro |
| D | Search snippet only (no direct page) | Last resort, flag as unverified |

## Pitfalls
- Generic queries ("Fresno yoga studio owner") often return directory/listings, not individual names
- Business-only pages (no named individual) must be excluded per task rules
- "Owner" in LinkedIn description may be self-listed — verify against business site snippet when possible
