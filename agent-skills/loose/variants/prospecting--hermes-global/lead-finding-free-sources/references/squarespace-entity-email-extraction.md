# Squarespace Staff Extraction: Entity-Encoded Emails & RETURNING id Pattern

Discovered during First Presbyterian Church of Atlanta extraction (Jul 11, 2026).

## Squarespace Mailto Quirk

Squarespace entity-encodes email addresses in the **visible link text** (inside the `<a>` tag's inner HTML), making them unreadable by eye. But the `mailto:` URI attribute always contains the decoded plaintext address.

**Example from raw HTML:**
```html
<a href="mailto:tsundermeier@firstpresatl.org">
  <span class="__eae_cssd">&#116;&#115;&#117;&#110;&#100;&#101;&#114;&#109;&#101;&#105;&#101;&#114;
  &#64;&#102;&#105;&#114;&#115;&#116;&#112;&#114;&#101;&#115;&#97;&#116;&#108;&#46;&#111;&#114;&#103;</span>
</a>
```

The `mailto:tsundermeier@firstpresatl.org` in the `href` attribute is the decoded email. The entity mess inside `<span>` is what the user sees — extract from the URI, not the display text.

### Extraction Pattern (Bash)
```bash
grep -oP 'mailto:\K[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}' page.html | sort -u
```

### Extraction Pattern (Python)
```python
import re
emails = re.findall(r'mailto:([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', html)
```

## Name Extraction Challenge

On Squarespace staff pages, staff **names** are in `<h3>` or `<h4>` headings above photos, while **emails** are in `mailto:` links in a separate DOM subtree (below the photo, mixed with role title). Proximity matching (nearest heading before mailto) often returns the **role title**, not the person's name.

**Workaround:** Extract names and emails independently, then match manually:
- Names from headings: `grep -oP '>[A-Z][a-z]+ [A-Z][a-z]+(?: [A-Z][a-z]+)?</' page.html`
- Filter out role-based noise: grep -vi 'staff\|director\|coordinator\|manager\|controller\|payroll\|chief\|officer\|secretary\|operations\|finance\|volunteer\|outreach\|communications\|formation\|discipleship\|technology\|media\|president\|vice\|senior\|associate\|administrative\|administrator\|human resources'
- Match by cross-referencing email local-part with name initials

## Batch Insert with RETURNING id (for Pipeline Linking)

When inserting staff leads, you need both a `people.people` record AND a `people.pipelines` record linked by `person_id`. Use `RETURNING id` to capture generated IDs:

```python
import psycopg2, psycopg2.extras

conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
cur = conn.cursor()

# Step 1: Insert people with RETURNING id
rows = [(fn, ln, "Atlanta", "GA", "church_staff", 55, occ, ["geo:atlanta_50mi"], email, json.dumps({"email": email})) for ...]
psycopg2.extras.execute_values(
    cur,
    "INSERT INTO people.people "
    "(first_name, last_name, city, state, source, lead_score, "
    "occupation, tags, primary_email, extra_data) VALUES %s "
    "RETURNING id",
    rows,
    template="(%s, %s, %s, %s, %s, %s, %s, %s::text[], %s, %s::jsonb)",
    page_size=200
)
inserted_ids = [row[0] for row in cur.fetchall()]
conn.commit()
print(f"Inserted {len(rows)} people, got IDs: {inserted_ids[:3]}...")

# Step 2: Create pipeline entries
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
print(f"Created {len(pipeline_rows)} pipeline entries")
```

**Key details:**
- The `tags` column is `text[]` — use `%s::text[]` when passing Python lists
- The `extra_data` column is `jsonb` — use `%s::jsonb` when passing JSON strings
- `ON CONFLICT DO NOTHING` on pipelines prevents duplicates if the person already has a pipeline record
- Without `RETURNING id`, you'd need a separate SELECT to find the inserted IDs — which is slow on the 200M-row people.people table
