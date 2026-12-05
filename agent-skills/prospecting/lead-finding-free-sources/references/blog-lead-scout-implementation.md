# Blog Lead Scout Implementation Notes

## Database Insert Workaround (June 27, 2026)

The `people_unified.people` table has an `id` column that appears to require explicit values - serial/auto-increment is not functional. Workaround:

```bash
# Get max ID first
MAX_ID=$(psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT MAX(id)+1 FROM people.people;")

# Insert with explicit ID
psql -h /var/run/postgresql -U successbrian -d people_unified -c "
INSERT INTO people.people (id, first_name, last_name, source, tags, status) 
VALUES (${MAX_ID}, 'FirstName', 'LastName', 'blog-scout', ARRAY['blogger'], 'prospect');"
"
```

## Prospect Sources for Blogging Niche

### High-Yield Source Type: "Work with Me" / Collaboration Pages
Bloggers with "Work with Me", "Collaborate", "Contact", or "Hire Me" pages often list emails publicly.

**Search patterns:**
- `"work with me" email blogger blog -pinterest`
- `"collaborate" email blogger contact`
- `"contact me" email "blog" "help"`
- `"guest post" "write for us" email blog`

**What to extract:**
- Individual blogger names (first_name, last_name)
- Public contact emails from collaboration pages
- Source URL for verification

**Quality indicators:**
- Blog shows "Work with Me" or "Collab" messaging
- Email addresses on these pages are typically checked and responsive
- These bloggers are actively seeking partnerships/guest posts/advertisers

### Alternative Source: Blogging Forums and Help Requests
- Reddit r/Blogging: people asking for help starting/growing blogs
- Digital Point Blogging Forum: questions about monetization
- MelonLand Forum: "Need help starting a blog" threads

## Search Query Rotation for Timeouts

DuckDuckGo search backend times out on certain queries. Rotate queries:
1. Start with specific long-tail queries
2. If timeout, simplify the query
3. If still timeout, try "contact form" variations
4. Add `-pinterest -template` to avoid junk results

## Example Prospects Found

| Name | Source Pattern | Email Context |
|------|-------------|---------------|
| Jessica Cherry | "Work with Me" page | jessicacherryblogs@gmail.com |
| Anupama Dalmia | Author/Writer profile | anupama.dalmia@gmail.com |
| Serena Kelley | Trauma recovery blogger | hello@serenakelley.com |
| Christopher Jan | Guest post list curator | christopher@christopherjanb.com |

## Command Pattern for Batch Inserts

```bash
# All-in-one verification after insert
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
SELECT p.first_name, p.last_name, p.status, e.email 
FROM people.people p 
JOIN people.emails e ON p.id = e.person_id 
WHERE p.source = 'blog-scout' 
ORDER BY p.id;"
```