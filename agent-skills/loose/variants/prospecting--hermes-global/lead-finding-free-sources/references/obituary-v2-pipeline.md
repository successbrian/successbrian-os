# Obituary Mining V2 — Staging Table + LLM Extraction Pipeline

## Architecture (Updated June 10, 2026 Evening)

Four-cron pipeline:

| Time | Script | What It Does |
|------|--------|-------------|
| 8:00am | `legacy-nationwide.py` | Fetches ALL 10 Legacy.com paid-obit sitemaps (~10K obituaries, nationwide). Parses XML for name/city/date/newspaper. Batch dedup via temp table + COPY. |
| 8:30am | `obit-llm-extractor.py` | Processes Legacy entries (fetches full pages for ones that only have sitemap placeholder HTML; extracts from React JSON blobs via escaped regex). |
| 9:00am | `obit-miner-v2.py` | Scrapes ALL ~59 Pioneer Press obituary pages into staging table. No limit. |
| 9:15am | `obit-llm-extractor.py` | Processes Pioneer Press entries (already have full HTML). Extracts deceased name, city, survivors. Pushes to oliabo_leads. |

```mermaid
flowchart LR
    A["8am: Legacy sitemaps"] --> B["8:30am: LLM extractor"]
    C["9am: Pioneer Press"] --> D["9:15am: LLM extractor"]
    B --> E["oliabo_leads"]
    D --> E
```

## Key Design Decisions

### Why Stage Raw HTML
Previously, the script stripped HTML → ran regex → stored results in one shot. This was fragile because:
- Navigation noise (70+ lines of menus) drowned out the actual obituary content
- Regex broke on unusual patterns (ALL CAPS surnames, middle initials, non-standard punctuation)
- No way to re-process with better extraction later

V2 stores the raw HTML+text first. If the LLM extraction improves later, all historical data can be re-processed.

### Why NOT Paginate Pioneer Press
The Pioneer Press obituaries page (`twincities.com/obituaries/`) has no `rel="next"` link, no visible pagination controls, and returns ~59 obituary links per page. No second page was found. The 59 obits/page appears to be all recent listings.

### Sources Verified Working

**Nationwide (via XML sitemaps):**
| Source | URL | Obits per run | Status |
|--------|-----|--------------|--------|
| Legacy.com paid-obits sitemaps | `paid-obits-from-last-2-days-sitemap-{1..10}.xml` | ~10,000 | ✅ Structured XML, name/city/date. |
| Legacy.com by-name sitemaps | `obituaries/name/by-name-sitemap-{1..240}.xml` | ~12M total | ✅ Full archive. No dates in XML. URL-only. |

**Local MN:**
| Source | URL | Obits per run | Status |
|--------|-----|--------------|--------|
| Pioneer Press | `twincities.com/obituaries/` | ~59 | ✅ Clean HTML, no pagination |
| Legacy.com (Mpls-St Paul area) | `legacy.com/us/obituaries/local/minnesota/...` | ~11 | ✅ JS-rendered, Next.js data blob extraction |
| Star Tribune | `startribune.com/obituaries/` | 0 | ❌ HTTP 429 (Vercel) — see below |

**Dead sources (do not use):**
- `legacy.com/obituaries/startribune/obituary-sitemap.xml` → redirects to homepage
- `legacy.com/obituaries/{newspaper}/obituary-sitemap.xml` → all 832 redirect or return 429

### Star Tribune Block
Every request to `startribune.com/obituaries/` returns HTTP 429 with a Vercel challenge token. The script cannot bypass this. A message was sent to Meghan-June 10 asking for a solution (proxy, alternative URL, API access, etc.). Until resolved, Star Tribune obituaries are entirely missed.

## Script Locations

- `~/.hermes/scripts/legacy-nationwide.py` — Daily 8am cron (no_agent)
- `~/.hermes/scripts/obit-miner-v2.py` — Daily 9am cron (no_agent)
- `~/.hermes/scripts/obit-llm-extractor.py` — Daily 8:30am + 9:15am cron (no_agent)

## Test Results (June 10, 2026)

First test run of the pipeline on 10 Pioneer Press obituaries:

| Deceased Name | City Found | Survivors Found |
|--------------|-----------|----------------|
| Patricia DUFRESNE | ✅ yes | 0 (body text too noisy) |
| Jeanne BALDY | ✅ yes | 0 |
| Lawrence MCGOUGH | ✅ yes | 0 |
| Andrew SEMLAK | ✅ yes | 0 |
| Geraldine LADOUCER | ✅ yes | 0 |
| Shirley SANDIN | ✅ yes | 0 |
| Lois DREHER | ✅ yes | 0 |
| Joan FLETCHER | ✅ yes | 0 |
| Homer HANSEN | ✅ yes | 0 |
| Janice HESS | ✅ yes | 0 |

**Deceased name extraction: 100%** — All 10 names correctly identified from the title line ("Janice HESS Obituary -").
**City extraction: ~80%** — Found city for most (patterns match "of City, MN").
**Survivor extraction: 0%** — The Pioneer Press body text puts the "survived by" section below nav clutter. The stripped text loses the survivor context. Fix needed: extract from raw HTML's obituary-specific div (e.g. `entry-content` class) instead of the whole page.

## Bugs Fixed During Development

1. **`None.replace()` crash**: Default dict values of `None` crashed `.replace("'", "''")`. Fix: `_safe(val, default="")` wrapper.

2. **ALL CAPS surnames**: "Lesley MEAD" failed pattern `[A-Z][a-z]+ [A-Z][a-z]+`. Fix: `(?:[A-Z][a-z]+|[A-Z]{2,})` matches both "Mead" and "MEAD".

3. **Navigation noise**: First line "Lesley MEAD Obituary -" is the title. 70+ lines of navigation follow before the actual obituary body. Fix: parse the first line for the deceased name before the "Obituary" keyword.

4. **HTML entity issues**: `&#039;` and `&deg;` in stripped text break regex. Fix: feed the first 8000 chars of raw_text and use the title line (which doesn't contain HTML entities).

---

## LLM Extractor: Legacy Page-Fetch Feature

Added June 10 evening. The extractor (`obit-llm-extractor.py`) now fetches full pages for Legacy.com entries that only have sitemap placeholder HTML:

```python
# In main processing loop:
raw_text = obit["raw_text"]
raw_url = obit["url"]

# If Legacy entry with sitemap placeholder, fetch the real page
if raw_text.strip().startswith("<!--") or len(raw_text.strip()) < 200:
    try:
        real_html = fetch(raw_url)  # fetches from legacy.com
        clean = re.sub(r"<script[^>]*>.*?</script>", "", real_html, 
                      0, re.DOTALL | re.IGNORECASE)
        clean = re.sub(r"<style[^>]*>.*?</style>", "", clean, 
                      0, re.DOTALL | re.IGNORECASE)
        raw_text = re.sub(r"<[^>]+>", "\n", clean)
        raw_text = "\n".join(l.strip() for l in raw_text.split("\n") if l.strip())
        # Update staging with fetched content
        u = raw_url.replace("'", "''")
        h = real_html.replace("'", "''")[:50000]
        t = raw_text.replace("'", "''")[:15000]
        query(f"UPDATE lead_scraper.obituary_raw SET raw_html='{h}', raw_text='{t}' WHERE id={obit['id']};")
    except Exception as e:
        print(f"Page fetch failed: {e}")
```

**Caveat:** Legacy.com individual obituary pages are Next.js/React. The URL redirects to `/obituaries/search?query=name` — a search results page with 780K+ chars of React Server Components data. The obituary text is in escaped JSON within `self.__next_f.push(...)` chunks. Regex strip works but survivor extraction is unreliable without targeted React JSON parsing.
