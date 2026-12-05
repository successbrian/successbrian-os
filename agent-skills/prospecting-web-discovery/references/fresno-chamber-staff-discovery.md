# Fresno Chamber of Commerce Staff/Board HTML Discovery — Session 2026-09-10

## Context
This reference captures the HTML parsing patterns that successfully extracted named person leads from the Fresno Chamber of Commerce website (WordPress + Yoast SEO). These patterns apply to any chamber-of-commerce or similar organizational staff/board page where individuals are listed with names and roles.

## Why This Matters
- `web_extract` with DuckDuckGo ddgs backend returns search-only results; it cannot fetch page content.
- `browser_navigate` may time out or return truncated content for complex WordPress pages.
- Static `curl` + grep/regex on saved HTML reliably extracted names and roles when browser tools failed.

## What Worked: Direct-Page Name Extraction

### 1. Fresno Chamber Staff Page (`https://fresnochamber.com/our-staff/`)
**Page structure**: WordPress 7.1 + Yoast SEO + WPBakery Page Builder. Names appear in visible text after HTML tags are stripped.

**Extraction approach**:
- Strip all HTML tags → get plain text
- Split by newlines → examine each non-empty line
- Match lines containing a "First Last" pattern alongside role/organization keywords

**Pattern that matched** (Python regex on cleaned text):
```python
# Match lines with a name + role/org combination
re.search(r'[A-Z][a-z]+ [A-Z][a-z]+', line) and \
any(kw in line.lower() for kw in ['president', 'chief', 'officer', 'coordinator', 'manager', 'events', 'bookkeeper', 'membership', 'government', 'research', 'journalist'])
```

**Verified results** (8 leads extracted):
| Name | Role |
|------|------|
| Scott Miller | President / Chief Executive Officer |
| Gena Behrens | Chief Operating Officer |
| Ximena Ramos | Communications Coordinator |
| Tatevik Hovhannisyan | Events Manager |
| Faustino Ramos | Bookkeeper |
| Dejah Magaña | Membership and Program Coordinator |
| Samantha Forgey | Government Affairs |
| Chuck Radke | Research Journalist |

### 2. Fresno Chamber Board/Executive Page (`https://fresnochamber.com/our-board/`)
**Page structure**: Same WordPress setup. Names appear in `<h4>` tags and article body text.

**Extraction approach**:
1. **`<h4>` tags**: Match `<h4>Name</h4>` patterns — these often contain the person's name
2. **Article body text**: After stripping tags, match lines with "Name Organization" pattern

**Pattern that matched** (Python regex on board HTML):
```python
# Extract names from <h4> tags
re.findall(r'<h4>([^<]+)</h4>', html)

# Or strip tags and match "First Last | Organization" or "First Last, Organization"
```

**Verified results** (27 board members + exec committee extracted):
- Executive Committee: Nick Rocca (Rocca Ranches), Christa Atchley (Community Health System), Ed Dunkel (Precision Civil Engineering), Derek Franks (Lee's Air), Blair Smittcamp-Martin (Wawona Frozen Foods), Matt Morse (Nexstar Media Group Inc.), Bruce Batti (Jeffrey Scott Agency), Tom Ferdinandi (Milano Restaurants Int'l)
- Board members: William Avakian, Andrea Benson, Mike Betts, Anna Brooks, Garrett Klassy, Gino Cayanan, Joe Denham, Monica Diaz, Jimmy Dunn, Julie Ford-Tymn, Patty Hixson, Debbie Hunsaker, Corey Jackson, Shahzad Jahromi MD, Tracy Kashian, Ian Lemay, Laura Martina, Liz McIlvaine, Will Oliver, Martin Suarez, Ian Wieland

### 3. WeddingWire Vendor Page (`https://www.weddingwire.com/.../wedding-planners/803D-15-rca.html`)
**Page structure**: WeddingWire vendor tile with description text.

**Extraction approach**:
- Look for `<p class="vendorTile__description">` or similar description elements
- Extract text within — may contain "led by [Name]" pattern

**Verified result**:
| Name | Role |
|------|------|
| Theresa Miner | Wedding Vibe Central, wedding planner serving Fresno, CA |

## What Failed (JS-Rendered Pages)
- **Clovis Chamber** (`https://clovischamber.com/`): Uses LeadConnector/HighLevel CMS (Framer/React SPA). Static `curl` returns full HTML but no visible name/role text — all content is injected via JavaScript after page load. Exclude from static-HTML discovery.
- **Legion Fitness Center** (`https://legion-fitnesscenter.com/trainers/`): Similar JS-rendered content. Found Ross Anderson via JSON-LD in page source, but city verification failed, so excluded.
- **Rula therapists page** (`https://www.rula.com/therapists/ca/fresno/`): Fetched but not parsed in this session.

## Fallback When Neither Tool Works
When both `web_extract` (search-only) and `browser_navigate` fail:
1. Use `web_search` result snippets to identify candidate names
2. Mark `phone: null, email: null` and flag as "snippet-only, unverified on-page"
3. Prefer direct-page evidence; search-snippet evidence is a last-resort fallback
4. Document the source URL and snippet text verbatim

## Evidence-Quality Level
| Level | Source | Use |
|-------|--------|-----|
| A | Direct practitioner/staff page with name + role + city | Include with confidence |
| B | LinkedIn profile with title + location | Include, phone/email null |
| C | Search snippet naming person + role + city | Last resort, flag as unverified |
| D | Business page without named individual | Exclude per task rules |

## Integration with `prospecting-web-discovery` Skill
This reference file is part of the `prospecting-web-discovery` skill (SKILL.md). When running web-based lead discovery for Fresno-metro chambers:
1. Try `web_search` with targeted queries first
2. If results contain direct URLs → fetch with `terminal(curl)` → parse with patterns above
3. If page is JS-rendered (no name text in static HTML) → skip; try alternative source
4. If only snippets available → include with `phone: null, email: null` and note "snippet-only"
5. Always retain: source_url, evidence (verbatim snippet or page excerpt), city, role

## Known Quirks
- WordPress Yoast SEO `<script type="application/ld+json">` contains structured data but is not directly useful for name extraction via regex
- WPBakery shortcodes and inline styles add noise; strip all tags before pattern matching
- `<h4>` tags on chamber boards often contain just the name — these are reliable extraction points
- Page "modified" dates in meta tags confirm freshness (e.g., 2026-06-26 for staff, 2026-04-23 for board)