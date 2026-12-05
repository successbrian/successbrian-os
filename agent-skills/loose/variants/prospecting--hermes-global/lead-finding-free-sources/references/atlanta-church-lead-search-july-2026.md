# Atlanta Church Staff Directory Search — July 2026

## Results Summary

Atlanta metro church staff directories are **not uniformly blocked** — the outcome depends on the church's CMS. Squarespace churches work well; JS-rendered churches do not.

## Working Churches (Squarespace)

| Church | URL | HTTP | Yield | Technique |
|--------|-----|------|-------|-----------|
| First Presbyterian Church of Atlanta | `/staff` | 200 (595KB) | **30+ staff with real emails** | Squarespace, `mailto:` links in clean HTML |

### Extraction Method (First Pres ATL)

```bash
# Extract all mailto emails from the Squarespace page
grep -oP 'mailto:\K[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}' firstpresatl_staff.html | sort -u

# Extract staff names from <h3>/<h4> headings
grep -oP '(?<=sqs-html-content">)[^<]*<h[34][^>]*>[^<]*</h[34]>' page.html
```

The `insert-firstpresatl.py` script in `.hermes/scripts/` handles the full insert pipeline:
1. Extracts names + emails from known staff
2. Inserts into `people.people` with `RETURNING id`
3. Creates `people.pipelines` entries linked by `person_id`
4. Creates `people.emails` entries for each email

**Result:** 44 total First Pres ATL staff inserted into `oliabo_atlanta` pipeline (22 initial + 15 from initial batch + 7 additional from a second pass).

## Churches Tested — Blocked

| Church | URL | Result | Reason |
|--------|-----|--------|--------|
| North Point (Alpharetta) | `/staff` | 21KB, no mailto | React/Rails app |
| Passion City | `/about/our-team` | 5KB, blocked | Cloudflare challenge |
| Buckhead Church | `/staff` | 143 bytes | Blocked/gateway |
| Peachtree Presbyterian | `/staff` | 161KB, no mailto | JS-rendered shell |
| Dunwoody UMC | `/staff` | 280KB, only 1 generic email | No individual mailto links |
| Mt. Bethel Church | `/staff` | 127KB, 1 real email | Mostly JS-rendered |

## How to Test a Church

```bash
# Quick viability check
http_code=$(curl -s -o /dev/null -w "%{http_code}" -L -A "Mozilla/5.0" --max-time 8 "$url")
size=$(wc -c < "$html_file")
emails=$(grep -oP 'mailto:\K[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}' "$html_file" | sort -u)

# Viable if: HTTP 200, size > 50KB, 3+ mailto links with individual emails
```

## Detection Heuristic

Before scraping a church, test with curl:
- **Squarespace** (high yield): Large HTML (300KB+), `SQUARESPACE_CONTEXT` in JS, `mailto:` links in `<a href>` attributes
- **Plain HTML/CMS** (medium yield): Clean HTML, headings with names, `mailto:` links
- **JS-rendered** (no yield): Small HTML shell (<50KB), no `mailto:` links, React/Rails/Next.js hydration scripts
- **Cloudflare**: HTTP 403/503, "You have been blocked", no visible content

## Insert Pattern (Dual DB: people.people + people.emails + people.pipelines)

When insetting church staff leads, write to three tables:

```python
import psycopg2, psycopg2.extras, json

conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
cur = conn.cursor()

# Step 1: Insert people with RETURNING id
rows = [(fn, ln, "Atlanta", "GA", "atlanta_search", score, occ,
         ["geo:atlanta_25mi", "church_staff"], email,
         json.dumps({"role": occ, "church": "First Presbyterian Church of Atlanta"}))]
psycopg2.extras.execute_values(cur,
    "INSERT INTO people.people (first_name, last_name, city, state, source, lead_score, "
    "occupation, tags, primary_email, extra_data) VALUES %s RETURNING id",
    rows, template="(%s, %s, %s, %s, %s, %s, %s, %s::text[], %s, %s::jsonb)", page_size=200)
inserted_ids = [row[0] for row in cur.fetchall()]

# Step 2: Insert email records
email_rows = [(pid, email, "work", "valid", "atlanta_search")
              for pid, (fn, ln, email, occ, score) in zip(inserted_ids, staff)]
psycopg2.extras.execute_values(cur,
    "INSERT INTO people.emails (person_id, email, email_type, holehe_status, source) VALUES %s "
    "ON CONFLICT DO NOTHING",
    email_rows, template="(%s, %s, %s, %s, %s)", page_size=200)

# Step 3: Create pipeline entries
pipeline_rows = [(pid, 'oliabo_atlanta', 'suspect', 'church_scrape') for pid in inserted_ids]
psycopg2.extras.execute_values(cur,
    "INSERT INTO people.pipelines (person_id, pipeline, status, entry_method) VALUES %s "
    "ON CONFLICT DO NOTHING",
    pipeline_rows, template="(%s, %s, %s, %s)", page_size=200)
conn.commit()
```

**⚠️ Critical:** Always use `RETURNING id` when inserting into people.people. The table has 200M+ rows and a post-insert SELECT to find the new row will time out.

## Strategy for Future Cycles

1. **Test each church's `/staff` page** with curl first — look for Squarespace indicators
2. **Skip JS-rendered churches immediately** (no time wasted)
3. **Small/independent churches** are more likely to use Squarespace or simple CMS
4. **Major mega-churches** (North Point, Passion City, etc.) are all JS-rendered — skip
5. **Target order**: Squarespace > WordPress (plain HTML) > Wix > everything else

## Related

- `atlanta-search-cycle` skill — main Atlanta workflow
- `lead-finding-free-sources` Source Type 1 (base technique for churches that work)
- `references/squarespace-entity-email-extraction.md` — Squarespace email extraction details
