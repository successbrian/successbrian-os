# Aug 30, 2026 — Podcast RSS CDATA + Role-Email Filter Fix

## Problem

During a podcast-RSS blog-scout cron run, 29 prospects were inserted but 14 were junk:

| ID | Name | Email | Reason |
|----|------|-------|--------|
| 848 | Roli Books | originals@hubhopper.com | Business name + hosting platform |
| 849 | Pete Frost | thesmalllakecitypodcast@gmail.com | Show-name email |
| 851 | Pepper Makepeace | admin@smallbusinesssisterhood.com | **Role prefix `admin@` not caught** |
| 855 | CDATA-wrapped name | CDATA-wrapped email | **CDATA not stripped from XML** |
| 858 | Modern Product Minds | dan@modernproductminds.com | Business name |
| 860 | Andreessen Horowitz | content+a16zpodcast@a16z.com | VC firm + platform-injected email |
| 861 | iHeartRadio Podcasts | iheartradiopodcasts@bellmedia.ca | Company name |
| 866 | NerdBurger FoodBlog | nerdburgershow@aol.com | Show name |
| 867 | CDATA-wrapped name | firstory.inc+podcast+hash@gmail.com | **CDATA + platform-injected email** |
| 868 | Blog - WTF Health | whatsthefuturehealth@gmail.com | Show name |
| 869 | Liberation Travel | info@liberation.travel | **Role prefix `info@` not caught** |
| 870 | Dr. David Hanscom | admin@rel-mar.com | **Role prefix `admin@` not caught** |
| 873 | Christopher R. Bruce | cbruce@nugentlawfirm.com | Law firm domain |

## Root Causes & Fixes

### 1. CDATA not stripped from RSS XML

The `<itunes:email>` field is commonly wrapped in CDATA sections:
```xml
<itunes:email><![CDATA[mick.bourgois@gmail.com]]></itunes:email>
```

The regex captures the raw CDATA-wrapped content, so the extracted email contains CDATA artifacts.

**Fix**: Strip CDATA wrappers from the RSS XML **before** any regex extraction:
```python
rss_xml = re.sub(r'<!\[CDATA\[(.*?)\]\]>', r'\1', rss_xml)
```

### 2. Role-based email prefix not caught

The original `GENERIC_EMAIL_RE` pattern required a `+` after the prefix (e.g. `info+tag@`), missing plain `admin@`, `info@`, `team@`, `office@`.

**Fix**: Check the base local part (before any `+` tag) against a set:
```python
local = email.split('@', 1)[0]
local_base = local.split('+')[0]
if local_base in ('info', 'admin', 'support', 'hello', 'team', 'contact',
                  'press', 'office', 'editor', 'feedback', 'podcast',
                  'podcasts', 'sales', 'marketing', 'careers', 'hr',
                  'legal', 'ops', 'service'):
    return True  # reject
```

**Additional**: Platform-injected emails like `firstory.inc+podcast+<hash>@gmail.com` or `podcastsNN+<hex>@anchor.fm` use dotted-prefix + multiple + tags. Reject via regex: `^[a-z]+\.[a-z]+\+[a-z]+\+[a-z0-9]+@`.

### 3. itunes:author fallback for show-name cases

When `<itunes:name>` contains a show/business name, `<itunes:author>` often contains the real person's name. Update Workflow A step 4 to include this fallback.

### 4. DB connection drop during insert loop

Connection dropped mid-insert with 'server closed the connection unexpectedly' after ~14 consecutive inserts.

**Fix**: Wrap DB operations with `ensure_conn()` health check that reconnects on failure:
```python
def ensure_conn():
    try:
        cur.execute("SELECT 1")
    except Exception:
        print("  Connection lost, reconnecting...")
        conn = psycopg2.connect(DB_DSN)
        conn.autocommit = True
        cur = conn.cursor()
```

## 15 Clean Prospects Retained

| Name | Email | Source Podcast |
|------|-------|----------------|
| Natalie Forslind | ayearofwriting@blackdiary.se | Write & Accelerate |
| r. r. campbell | rrcampbellwrites@gmail.com | The Writescast Network |
| JoAnne Turner | asexuality201@substack.com | I Don't Know If This Counts |
| Josh Constine | joshsc@gmail.com | PressClub |
| Nicolas Cole | hello@ship30for30.com | The Art & Business of Writing |
| Mark Simon | journalismsalute@gmail.com | The Journalism Salute |
| Emma Bostian | hello@ladybug.dev | Ladybug Podcast |
| Simon Owens | simonowens@gmail.com | The Business of Content |
| Kim Thompson-Pinder | kim@authortoauthority.com | Author to Authority |
| Jace Milam | thecomicsourceblog@gmail.com | The Comic Source Podcast |
| Danny Hicks | dannysr98@yahoo.com | Sandy Destinations Blog |
| Anish Pereira | thefitwanderer7@gmail.com | Food Blogging Vlogging |
| Colleen Gulick | cgulick11@gmail.com | GOOD IDEA Audio Blog |
| Janice Berliner | getfitwithjanice@gmail.com | Janice's Fitness Blog |
| Michael P Wright | mrwry7@gmail.com | Mike Writing Narrated Blog |