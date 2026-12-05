# First Presbyterian Church of Atlanta Staff Extraction — Jul 11, 2026

## Discovery
First Presbyterian Church of Atlanta (`firstpresatl.org/staff`) is a Squarespace-powered church staff directory that yielded **22 real emails with real person names** — all staff at an Atlanta church.

## URL
`https://www.firstpresatl.org/staff`

## Platform
**Squarespace.** The mailto links in the rendered HTML use entity-encoded characters (`&#64;` for `@`, `&#46;` for `.`) in the visible link text, but the `mailto:` URI attribute contains the decoded address.

## Extraction Commands

```bash
# Fetch the staff page
curl -s -H 'User-Agent: Mozilla/5.0' 'https://www.firstpresatl.org/staff' -o /tmp/firstpres.html

# Extract emails from mailto URIs
grep -oP 'mailto:\K[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}' /tmp/firstpres.html

# Extract candidate names from heading tags (filter role-based noise)
grep -oP '>[A-Z][a-z]+ [A-Z][a-z]+(?: [A-Z][a-z]+)?</' /tmp/firstpres.html \
  | grep -vi 'staff\|ministry\|director\|coordinator\|manager\|controller\|payroll\|clerk\|chief\|officer\|assistant\|secretary\|preschool\|operations\|campus\|finance\|volunteer\|outreach\|membership\|giving\|capital\|stewardship\|president\|vp\|vice\|director\|senior\|associate\|administrative\|technology\|media\|communications\|formation\|discipleship'
```

## Name → Email Matching Challenge

Squarespace church staff pages put the **staff name** in an `<h3>` or `<h4>` heading above a staff photo, while the **email** is in a `mailto:` link in a separate DOM subtree (below the photo, mixed with role title and phone). Simple proximity matching (nearest `<h3>` before `mailto:`) returns the **role title**, not the person's name.

### Solution: Manual Cross-Reference
Extract all names from `<h3>/<h4>` headings and all emails from `mailto:` URIs independently, then manually match by:
1. Looking at the email local part (username) — many match the person's first+last name initial pattern
2. Cross-referencing against the extracted full-name list
3. Marking uncertain matches with `?` — it's better to have a lead with an uncertain name+email than to skip it

### Known Name→Email Mappings (Verified)

| Name | Email | Role |
|------|-------|------|
| Thomas Sundermeier | tsundermeier@firstpresatl.org | Senior Pastor |
| Beverly Heath | bheath@firstpresatl.org | Ministry Coordinator |
| Shea Hartman | shartman@firstpresatl.org | Associate Pastor |
| Kathy Eldridge | keldridge@firstpresatl.org | Chief Controller |
| Darryl Payne | dpayne@firstpresatl.org | Assistant Controller |
| Teresa Edelman | tedelman@firstpresatl.org | Payroll Clerk |
| Bethany Galvin | bgalvin@firstpresatl.org | Ministry Coordinator |
| Molly Faircloth | mfaircloth@firstpresatl.org | Admin Officer |
| Sheila Daniely | sdaniely@firstpresatl.org | HR Manager |
| Austen Smith | asmith@firstpresatl.org | Staff |
| Sindhu Giedd | sgiedd@firstpresatl.org | Staff |
| Wilson Covington | wcovington@firstpresatl.org | Staff |
| Bennie Crawford | bcrawford@firstpresatl.org | Staff |
| Steven Martin | smartin@firstpresatl.org | Staff |
| Ben Fletcher | bfletcher@firstpresatl.org | Staff |
| Chloe Giron | cgiron@firstpresatl.org | Staff |
| Eddy Romero | eromero@firstpresatl.org | Staff |
| Dolly Purvis | dpurvis@firstpresatl.org | Staff |
| Jacob Ivey | jivey@firstpresatl.org | Staff |
| Quanishia Dixon | qdixon@firstpresatl.org | Staff |
| Thomas Bara | tbara@firstpresatl.org | Staff |
| Daniel Bara | dbara@firstpresatl.org | Staff |

## Insertion Pattern

```python
import psycopg2, psycopg2.extras, json

conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
cur = conn.cursor()

# Batch insert people with RETURNING id to get generated PKs
rows = [(fn, ln, city, state, source, score, occ, tags, email, extra_json) for ...]
psycopg2.extras.execute_values(
    cur,
    "INSERT INTO people.people "
    "(first_name, last_name, city, state, source, lead_score, "
    "occupation, tags, primary_email, extra_data) VALUES %s "
    "RETURNING id",
    rows,
    template="(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)",
    page_size=200
)
inserted_ids = [row[0] for row in cur.fetchall()]
conn.commit()

# Create pipeline entries for each inserted person
pipeline_rows = [(pid, 'oliabo_atlanta', 'suspect', 'discovery') for pid in inserted_ids]
psycopg2.extras.execute_values(
    cur,
    "INSERT INTO people.pipelines "
    "(person_id, pipeline, status, entry_method) VALUES %s "
    "ON CONFLICT DO NOTHING",
    pipeline_rows,
    template="(%s, %s, %s, %s)",
    page_size=200
)
conn.commit()
```

**Key detail:** Using `RETURNING id` on the people insert lets you capture the generated PKs and immediately create linked pipeline entries in a second `execute_values` call.

## Quality Scoring
- Senior Pastor / Associate Pastor → 70-75 (influential, community connector)
- Ministry Coordinator → 60 (wellness-adjacent role)
- Admin/Finance staff → 50 (employed at church, community connected)
- General staff → 55

## What Worked
- First Presbyterian Church of Atlanta was not previously scraped (the Jul 7 session listed "First Presbyterian Midtown (404)" — different URL path)
- All 22 emails were valid staff addresses, not role-based (info@, contact@)
- The church is in **Buckhead/Midtown Atlanta** — prime Oliabo target area

## Related References
- `2026-07-07-church-directory-extraction.md` — broader scan of 17 Atlanta churches, same extraction technique
- `../../SKILL.md` — atlanta-search-cycle skill with full cycle workflow
