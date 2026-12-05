# Podcast RSS Blog Scouting v2.1 — Session Aug 28, 2026 (Cron Run)

## Summary
**295 unique podcasts processed, 31 net-new valid blogger prospects inserted, 13 invalid entries cleaned up post-insert.**

## Technique: Apple Podcasts Search API → RSS `<itunes:owner>` → strict filter → psycopg2 insert

### Expanded Search Terms (29)
```
start+a+blog, blog+monetization, blog+tips, blog+traffic, blog+seo,
blog+income, blog+writer, blog+side+income, content+creator+blog,
blog+personal+finance,
blogger+lifestyle, travel+blogger, food+blogger, tech+blogger,
fitness+blogger, mom+blogger, digital+nomad+blog, solo+entrepreneur+blog,
personal+brand+blog, content+strategy+blog, blogging+for+beginners,
how+to+blog, blog+growth, make+money+blogging, affiliate+marketing+blog,
blog+seo+tips, blog+traffic+growth, content+marketing+blog, blog+2025
```

### Key Fixes from v2 → v2.1

#### 1. Case-Insensitive CDATA Stripping
RSS feeds use both `<![CDATA[...]]>` and `<![cdata[...]]>` (lowercase). v1 regex was case-sensitive.
```python
name = re.sub(r'<!\[cdata\[(.*?)\]\]>', r'\1', name, flags=re.IGNORECASE)
name = re.sub(r'<!\[CDATA\[(.*?)\]\]>', r'\1', name)
```

#### 2. Co-Host Comma Splitting
`itunes:name` often contains co-hosts: `"Tom Drake, Miranda Marquit"` → extract lead name `"Tom Drake"`.
```python
# Split on comma, take first segment if it looks like a person
if ', ' in name and is_single_person(first_segment):
    return first_segment
```

#### 3. Extended Generic Email Filters
Added platform/institutional patterns:
```python
r'^feeds@',           # feeds@soundcloud.com, feeds@spreaker.com
r'^staff@',           # staff@toginetradio.com
r'^podcasts@',        # podcasts@teamspi.com
r'^hallo@',           # hallo@miakeller.com (German role prefix)
r'^customer@',        # customer@booksreader.space (audiobook narrators)
r'@nytimes\.com$',    # institutional
r'@purdue\.edu$',     # .edu academic
r'@.*\.edu$',         # all .edu
r'@.*\.gov$',         # all .gov
r'info\+[a-f0-9]{8,}@',  # platform hash: info+<20+ hex>@mg-eu.acast.com
```

#### 4. Non-Person Name Validators
Reject known false-positive patterns:
```python
# Suffixes (podcast titles, company names)
NON_PERSON_SUFFIXES = re.compile(
    r'(Podcast|Show|Network|Group|Media|Family|LLC|Inc|Studio|Productions|'
    r'Collective|University|Society|Church|Ministry|Organization|GmbH)',
    re.IGNORECASE,
)

# First-word patterns (brand names, show titles)
NON_PERSON_FIRST_WORDS = re.compile(
    r'^(The|A|An|How|Find|Our|Your|Get|Start|This|These|Those|'
    r'Side|Build|Content|Optimal|Digital|Impact|Data|Creative|'
    r'Couple|Pam|Radiant|Virtual|Confident|New|Brown|Writer|Blogger|'
    r'Adsy|Mokkup|Gigs|Gigaxon|Feast|Marketing|Everything|Simple|'
    r'Crazy|Endless|Sgt|Books|Tax|Key2|Spanishland|Design|Affiliate|'
    r'First|Last)', re.IGNORECASE,
)

# Explicit drop list
DROP_NAMES = {
    'Exit Five', 'Omniscient Digital', 'Miss Information',
    'Fitness Freak!', 'Launch Solid / Startups',
    'Get Shameless About Money', 'New York Times Opinion',
    'Brown Vegan', 'TWB Podcast', 'Rick Blog Podcast',
    'Purdue University', 'Optimal Living Daily LLC',
    'Mokkup.ai', 'Seoholics GmbH', 'Impact-Pages.de',
    'the CLICKQE', 'Roll Mongers Podcast Network',
}
```

#### 5. Single-Person Validator
```python
def is_single_person(name):
    parts = name.split()
    if len(parts) < 2: return False
    if any(p.isupper() or p.islower() for p in parts): return False
    if re.search(r'\d', name): return False
    if name[0].islower(): return False
    return True
```

### Insert Results

| Inserted (31) | Cleaned Up (13) |
|---------------|-----------------|
| Jamila Souffrant | Exit Five (company) |
| Joseph Otieno | Omniscient Digital (company) |
| Jim Galiano | Miles Halter (feeds@spreaker.com) |
| Matt Hochberg | Salvador Briseno (audiobook) |
| Stewart Wilson | Jevon Duke (audiobook) |
| Cara Alwill | Markell Dalton (audiobook) |
| Eric Siu | Corey Brettschneider (.edu) |
| Michael Covel | Miss Information (podcast title) |
| Mike Allton | Der Zwillingsherz Talk (show title) |
| Stephen Lahey | Tim Peffers (podcasts@) |
| ... +21 more | Launch Solid / Startups (company) |
| | Fitness Freak! (not person) |
| | Mia Keller (hallo@) |

### DB Cleanup Pattern (FK Cascade)
```sql
-- MUST delete from tasks FIRST (holehe_enrich inserts tasks rows within seconds)
SET statement_timeout = 0;
DELETE FROM people.tasks WHERE person_id IN (...);
DELETE FROM people.emails WHERE person_id IN (...);
DELETE FROM people.people WHERE id IN (...) AND source='blog-scout';
```

### Verification Query (post-insert sanity check)
```sql
SELECT id, first_name, last_name, e.email
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.source='blog-scout' AND p.id > <last_run_max_id>
AND (
    p.last_name ~* '(Podcast|Show|Network|Group|Media|Family|LLC|Inc|Studio|Productions|Collective|University)$'
    OR p.first_name IN ('Exit','Omniscient','Miss','Fitness','Launch','Der','Tim','Miles','Salvador','Jevon','Markell','Corey')
    OR e.email ~* '(feeds@|staff@|customer@|podcasts@|hallo@|\.edu$|\.gov$)'
);
```

### Script Reference
See `/tmp/blog_scout_podcast_v2.py` — full v2.1 implementation with all fixes.

### Yield Curve
- 10 search terms (Aug 28 Session 1): 106 podcasts → 9 net-new
- 29 search terms (this run): 295 podcasts → 31 net-new (after cleanup)
- **Diminishing returns** — existing DB saturation at ~7,300 blog-scout entries
- Next frontier: GitHub personal blog repos (proven 446 net-new in cron #9)