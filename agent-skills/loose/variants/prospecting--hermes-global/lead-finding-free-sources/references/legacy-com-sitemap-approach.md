# Legacy.com Nationwide Sitemap Approach (June 10, 2026)

## Discovery

Legacy.com (owned by Great Hill Partners PE firm, CEO Stacy Berman,
Evanston IL) exposes XML sitemaps of ALL paid obituaries from the
last 2 days. No authentication, no rate limiting observed.

## Sitemap Index

URL: `https://www.legacy.com/paid-obits-from-last-2-days-sitemap-index.xml`

Points to 10 sub-sitemaps:

| File | Obituaries | Last Modified |
|------|-----------|---------------|
| sitemap-1.xml | ~994 | Today 18:50 UTC |
| sitemap-2.xml | ~996 | Today 16:16 UTC |
| sitemap-3.xml | ~997 | Today 15:02 UTC |
| sitemap-4.xml | ~996 | Today 12:27 UTC |
| sitemap-5.xml | ~997 | Today 10:13 UTC |
| sitemap-6.xml | ~997 | Today 00:13 UTC |
| sitemap-7.xml | ~999 | Yesterday 17:22 UTC |
| sitemap-8.xml | ~998 | Yesterday 15:03 UTC |
| sitemap-9.xml | ~995 | Yesterday 12:09 UTC |
| sitemap-10.xml | ~667 | Yesterday 06:01 UTC |

Total: ~9,600 obituaries every ~48 hours.

## Per-Newspaper Sitemaps (BROKEN)

URL: `https://www.legacy.com/obituaries/{newspaper}/obituary-sitemap.xml`
These redirect to the Legacy.com homepage. DO NOT use.

The obituary-sitemap-root.xml has ~832 newspaper partner entries but
they are stale (lastmod dates months old). The paid-obits sitemaps are
the only reliable current source.

## XML Parsing

The sitemap XML uses Google News namespace for metadata:

```xml
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">
  <url>
    <loc>https://www.legacy.com/us/obituaries/name/name-obituary?id=ID</loc>
    <news:news>
      <news:publication><news:name>Legacy.com</news:name></news:publication>
      <news:publication_date>2026-06-10T00:00:00.000Z</news:publication_date>
      <news:title>Name Obituary - City | Legacy Remembers</news:title>
    </news:news>
  </url>
</urlset>
```

### Python Regex Parsing (faster than XML lib for 10K entries)

```python
def parse_sitemap(xml_text):
    urls = re.findall(r'<loc>([^<]+)</loc>', xml_text)
    titles = re.findall(r'<news:title>([^<]+)</news:title>', xml_text)
    dates = re.findall(r'<news:publication_date>([^<]+)</news:publication_date>', xml_text)
    pubs = re.findall(r'<news:name>([^<]+)</news:name>', xml_text)

    for i, url in enumerate(urls):
        title = titles[i].replace("&amp;", "&").replace("&#039;", "'")
        name = re.match(r'^(.+?)\s+Obituary', title, re.I).group(1).strip()
        city = re.search(r'-\s+([^|]+)\s*\|', title).group(1).strip()
        yield {"url": url, "name": name, "city": city,
               "date": dates[i][:10], "newspaper": pubs[i]}
```

## Data Extraction from Individual Pages (for full obituary text)

Legacy.com individual obituary pages use Next.js. The URL
`/us/obituaries/name/{name}-obituary?id={id}` redirects to
`/obituaries/search?query={name}` — a search results page with 780K+
chars of React hydration data.

### Extracting Person Data from React JSON

The person data is embedded in escaped JSON within `<script>` tags
(`self.__next_f.push(...)`). The format is escaped:

```
\"full_name\":\"Patricia Carlson\"
\"bio\":\"Patricia Carlson, 78, passed away on May 29, 2026, in Edina...\"
\"locality\":\"Edina\"
\"person_id\":61664175
```

Extraction pattern:
```python
# Find names in escaped format
for m in re.finditer(r'\\"full_name\\":\\"([^\\\\]+)\\"', html):
    name = m.group(1)
    # Find bio nearby
    bio_m = re.search(r'\\"bio\\":\\"([^\\\\]+?)\\"', html[m.start()-1000:m.end()+2000])
```

~50 people per search page (the search results, not just the one
searched for). MN-specific search (`?query=Edina`) returns 50 names,
of which ~15-20 are genuinely MN-area.

## Batch PostgreSQL Pattern

### Problem
10K individual `SELECT 1 FROM table WHERE url = 'X'` queries is
too slow. The shell command length limit also breaks large VALUES lists.

### Solution: Temp Table + COPY

```python
def batch_check(urls):
    """Check which of 10K URLs are already stored."""
    # 1. Create temp table
    subprocess.run(["psql", "-U", "user", "-d", "db", "-c",
        "CREATE TEMP TABLE _tmp (url TEXT PRIMARY KEY) ON COMMIT DROP;"])

    # 2. Bulk load via COPY
    data = "\n".join(urls).encode()
    p = subprocess.Popen(["psql", "-U", "user", "-d", "db",
        "-c", "\\copy _tmp FROM STDIN;"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    p.communicate(input=data)

    # 3. JOIN to find existing
    result = subprocess.run(["psql", "-U", "user", "-d", "db",
        "-tA", "-c",
        "SELECT t.url FROM target_table t JOIN _tmp c ON t.url = c.url;"],
        capture_output=True, text=True)
    return set(result.stdout.strip().split("\n"))
```

### Batch Insert (500 at a time)

```python
def batch_insert(entries):
    batch_size = 500
    for i in range(0, len(entries), batch_size):
        batch = entries[i:i+batch_size]
        values = ", ".join(
            f"('{e['url']}', '{e['name']}', ...)" for e in batch)
        subprocess.run(["psql", "-U", "user", "-d", "db", "-c",
            f"INSERT INTO target VALUES {values} ON CONFLICT (url) DO NOTHING;"])
```

## Results (June 10, 2026 First Run)

- 9,636 obituaries downloaded and stored in ~30 seconds
- 6,595 with city information
- 9,636 with names and death dates
- 55 in MN target area (Edina, Minneapolis, St. Paul, etc.)

## Daily Cron

File: `~/.hermes/scripts/legacy-nationwide.py`
Schedule: daily 8am CDT
Script: no_agent = True (pure data pipeline, no LLM)

