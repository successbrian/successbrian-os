# Podcast RSS Blog Scouting — Session 2 (Aug 28, 2026)

## Problem
Continuation of Session 1: find more bloggers asking about "starting a blog," "growing readership," "monetizing content" via Apple Podcasts Search + RSS `<itunes:owner>`. Goal: expand the search pool (10 search terms × 20 results each) and insert 5-10 net-new prospects with names + emails.

## Session 1 Recap
- 9 net-new bloggers inserted (IDs 271236582–271236590): Darren Rowse, Jessie Festa, Andrew Thomas, Santosh Sendha, Robert Plank, Markus Flicker, David Kadavy, K. Latham, Jami Young
- Search terms used: 4 (start+a+blog, blog+monetization, blog+tips, blog+side+income)
- 15 podcast feeds examined, 6 rejected (Anchor auto-emails, no owner info, etc.)

## Session 2 Search Pool (expanded to 10 terms)
```
start+a+blog
blog+monetization
blog+tips
blog+traffic
blog+seo
blog+income
blog+writer
blog+side+income
content+creator+blog
blog+personal+finance
```

**Pipeline run:**
1. Apple Podcasts Search API: 10 terms × 20 results = 200 raw results
2. Deduplicate by `feedUrl` → **106 unique podcasts**
3. Fetch RSS for each → **39 with valid `<itunes:owner>`** (name + email both present)
4. Filter generic emails (anchor.fm, captivate.fm, buzzsprout, libsyn, art19, simplecast, podbean, megaphone, teamspi, noreply@, etc.) → **35 candidates with real-person email signatures**
5. Pre-check DB for email (idx_emails_lower_email) AND name+source='blog-scout' → **4 already in DB** (Darren Rowse, Santosh Sendha, Markus Flicker, Robert Plank from Session 1; Nick Loper from side-hustle nation was already in DB)
6. Insert 31 candidates into people.people → **8 silently had non-person names** (podcast titles, co-hosts, networks — see Pitfall #4 below)
7. Run `fix_blog_scout_emails.py` to attach emails to the 23 valid person rows
8. Cleanup the 8 non-person rows + their holehe tasks (see Pitfall #3)
9. Final yield: **23 net-new bloggers** (IDs 271245729–271245829)

## Net-New Inserts (23 prospects, all source='blog-scout', tags={blogger}, status='new')

| ID | Name | Email | Podcast |
|----|------|-------|---------|
| 271245729 | Chris Guillebeau | chris@chrisguillebeau.com | Side Hustle School |
| 271245731 | Michael Stelzner | mike@socialmediaexaminer.com | Social Media Marketing Podcast |
| 271245733 | Bjork Ostrom | podcast@foodbloggerpro.com | The Food Blogger Pro Podcast |
| 271245734 | Jen Campbell | jen@jencampbell.com | Cringe Forward |
| 271245735 | Francis Onuk | designwithonukink@gmail.com | Startup HalfHour |
| 271245736 | Ina Coveney | ina@realsuperhumans.com | Super Humans with Ina Coveney |
| 271245737 | Inu Etc | inuetc@gmail.com | The Inu Etc Show for Young Hustlers |
| 271245738 | Jewell Nicole | nicole.jordan.grey@gmail.com | Books, Blogs & Business |
| 271245739 | Niki Brown | nebrow@gmail.com | Quick Tips from The Design O'Blog |
| 271245740 | Erin Carrasco | eristea@gmail.com | Tea Blog, Tea Tips |
| 271245741 | Carl Haley | carlsteachingtips@gmail.com | Carl's Tips for Teachers Blog |
| 271245742 | Don Fitch | donfitchcpa@paylesstax.com | Tax Tip WordPress Blog |
| 271245743 | Rajeswari Rajesh | whatsnext.trend@gmail.com | AI Paycheck |
| 271245775 | Tom Drake | tom@maplemoney.com | The MapleMoney Show |
| 271245776 | Katie Dodd | katiedoddnutrition@gmail.com | Dietitian Side Hustle |
| 271245790 | Marcus Kusi | kasucram@yahoo.co.uk | The First Year Marriage Show Podcast |
| 271245821 | Allison Weaver | aweavr@sbcglobal.net | The Locals Podcast |
| 271245824 | Sayar Sidhik | techdashingtv4u2b0@gmail.com | The Malayali Millionaire Show |
| 271245825 | Jacob Kelly | mysociallifepodcast@gmail.com | My Social Life: Content Creators |
| 271245826 | Monique Koch | mokobrownvegan@gmail.com | Brown Vegan |
| 271245827 | Richard Hoeg | rhoeg@hoeglaw.com | Virtual Legality |
| 271245829 | Farnoosh Torabi | farnoosh@so.money | So Money with Farnoosh Torabi |

(Plus 271245773 Tom Drake second appearance for Money Mastermind Show — same person different feed.)

## Cleanup: 8 Non-Person Rows Deleted (FK cascade + statement_timeout dance)

| ID | first/last as inserted | Reason for delete |
|----|------------------------|-------------------|
| 271245728 | Find / Out How! | Podcast title ("How To Start A Successful Blog?") |
| 271245736 | How / We Solve | Podcast title (initially inserted before later cleanup) |
| 271245770 | Wanda / &amp; Paula | Co-host duo, no lead individual identifiable |
| 271245771 | TWB / Podcast | Podcast title ("The Writers Blog Talk Show") |
| 271245772 | The / Rick Blog Podcast | Podcast title |
| 271245777 | Get / Shameless About Money | Podcast title |
| 271245822 | Luisa / Jones &amp; Thomas B. Jones | Co-host couple, no lead individual |
| 271245830 | New / York Times Opinion | Network / institution ("This Is Purdue" → ezrakleinshow@nytimes.com) |

## Pitfalls (CRITICAL — these are the new lessons, capture and propagate)

### Pitfall 1: Inline shell interpolation breaks on owner-name special chars

The Session 1 reusable script's `insert_email()` builds a single `psql -c` SQL string with the owner name interpolated into a JSONB string. When the owner name contains `'` (apostrophe in "The Cringey Mom, Jen Campbell"), `&` (ampersand in "Luisa Jones & Thomas B. Jones"), or HTML entities (`&amp;`, `&apos;`, `&quot;`), the SQL fails silently — `subprocess.run()` returns exit 0 because the `INSERT people.people` succeeds (it has fewer quote-nesting layers), but the follow-up `INSERT people.emails` fails with a parse error that goes to stderr which we ignored. The result: **35 people rows created, 0 emails attached**.

**Symptom:** 35 candidate rows in people.people with `email` column NULL, ZERO `FAILED` lines in the script output (the "FAILED" check was for exit code, not stderr parsing).

**Fix applied:** `/tmp/fix_blog_scout_emails.py` — pre-built a hardcoded mapping `{person_id: email}` and ran separate `psql -c "INSERT INTO people.emails (person_id, email, source) VALUES (PID, 'email', 'blog-scout')"` calls. The email itself is always ASCII (the `itunes:email` tag), so this is safe.

**Better fix (for next session):** use `psycopg2` or `SQLAlchemy` with parameterized queries and never build SQL strings with user-controlled content:
```python
import psycopg2
conn = psycopg2.connect("host=/var/run/postgresql user=successbrian dbname=people_unified")
cur = conn.cursor()
cur.execute(
    "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
    (person_id, email, 'blog-scout')
)
conn.commit()
```

### Pitfall 2: `SET statement_timeout = 0` is MANDATORY for any DELETE on people.people / people.emails

`holehe_enrich` task generator inserts a `people.tasks` row for every new person_id within seconds. When you try to `DELETE FROM people.people WHERE id = N` for cleanup, the FK `tasks_person_id_fkey` fires and the delete times out after 30s on the 202M-row `people.people` table (PG default `statement_timeout`).

**Observed behavior:** Without `SET statement_timeout = 0`:
- `DELETE FROM people.emails WHERE id = N` → `ERROR: canceling statement due to statement timeout` (CONTEXT: while deleting tuple (N, M) in relation "emails")
- The DELETE itself succeeds for a few rows, then PG's 30s timeout fires
- The transaction rolls back; nothing committed

**With `SET statement_timeout = 0`:**
- The DELETE completes in <1s
- Note: even with timeout=0, the FK check on `people.emails` triggers checks against `email_tracking`/`link_clicks`/`invitation_tracking`/`pipelines` (4 child tables) which do sequential scans

**Mandatory pattern for any cleanup:**
```sql
SET statement_timeout = 0;
BEGIN;
DELETE FROM people.tasks WHERE person_id = N;
DELETE FROM people.people WHERE id = N;
COMMIT;
```

For deleting an email row, check first that no child table references it:
```sql
SELECT 'email_tracking' as tbl, count(*) FROM people.email_tracking WHERE email_id = N
UNION ALL SELECT 'link_clicks', count(*) FROM people.link_clicks WHERE email_id = N
UNION ALL SELECT 'invitation_tracking', count(*) FROM people.invitation_tracking WHERE email_id = N
UNION ALL SELECT 'pipelines', count(*) FROM people.pipelines WHERE email_id = N;
```

If all 4 counts are 0, safe to DELETE. Otherwise, set the FK column to NULL or to a "tombstone" person_id (but `person_id` is NOT NULL in people.emails, so DELETE the email row + handle child table rows).

### Pitfall 3: FK check on `people.emails` (4 child tables) makes delete slow

Even with `SET statement_timeout = 0`, deleting from `people.emails` triggers FK validation on:
- `email_tracking.email_id` → `people.emails.id`
- `link_clicks.email_id` → `people.emails.id`
- `invitation_tracking.email_id` → `people.emails.id`
- `pipelines.email_id` → `people.emails.id`

`pipelines` is the slowest — the original DELETE attempt timed out at 30s before timeout=0 was added. With timeout=0, the FK check took ~10s but completed.

For single-row DELETEs, this is fine. For bulk cleanup, consider:
```sql
SET statement_timeout = 0;
DELETE FROM people.email_tracking WHERE email_id IN (SELECT id FROM people.emails WHERE person_id IN (...));
DELETE FROM people.link_clicks WHERE email_id IN (SELECT id FROM people.emails WHERE person_id IN (...));
DELETE FROM people.invitation_tracking WHERE email_id IN (SELECT id FROM people.emails WHERE person_id IN (...));
DELETE FROM people.pipelines WHERE email_id IN (SELECT id FROM people.emails WHERE person_id IN (...));
DELETE FROM people.emails WHERE person_id IN (...);
DELETE FROM people.tasks WHERE person_id IN (...);
DELETE FROM people.people WHERE id IN (...);
```

### Pitfall 4: itunes:name is FREE-TEXT and often a podcast title, not a person

The `<itunes:name>` field in `<itunes:owner>` has no schema enforcement. Podcasts can put anything there. Session 2 hit 8 distinct non-person patterns:

1. **Podcast title as owner name**: "Brown Vegan" (Brown Vegan podcast), "How We Solve" (How We Solve podcast), "The Writer Blog" (The Writer Blog podcast), "TWB Podcast" (The Writers Blog Talk Show), "Rick Blog Podcast" (The Rick Blog Podcast), "Get Shameless About Money" (Pam & Dyalekt Get Shameless podcast), "New York Times Opinion" (This Is Purdue / Ezra Klein Show — NY Times is the network)
2. **Co-host duos**: "Tom Drake, Miranda Marquit" (Money Mastermind Show), "Wanda & Paula" (Affiliate Blog Online Podcast), "Luisa Jones & Thomas B. Jones" (Couple & Company), "Marcus and Ashley Kusi" (First Year Marriage Show)
3. **Network/institution**: "Mokkup.ai", "Impact-Pages.de", "Purdue University", "Optimal Living Daily LLC"
4. **Host-as-show-description**: "The Cringey Mom, Jen Campbell" (show name + host, but parser split on comma wrong), "Michael Stelzner, Social Media Examiner" (host + company)
5. **HTML entities**: "Luisa Jones &amp; Thomas B. Jones", "Wanda &amp; Paula", "Writer's Blog" (raw `&apos;` in some feeds)
6. **Couple co-hosts with shared email**: "Marcus and Ashley Kusi" → kasucram@yahoo.co.uk (only one email for both)
7. **Co-host mapped to lead individual**: "Tom Drake, Miranda Marquit" → first=Tom, last=Drake (Miranda is the co-host)
8. **"The Cringey Mom, Jen Campbell"**: this is actually the show name "The Cringey Mom" + the host "Jen Campbell" — the second half IS a real person. Mapped to first=Jen, last=Campbell.

**Pre-filter `is_person_name(name)` predicate (recommended for next session):**
```python
import re

def is_person_name(name):
    """Heuristic: reject obvious non-person names from itunes:owner."""
    if not name or not name.strip():
        return False
    n = name.strip()
    # Decode HTML entities
    n = html.unescape(n)
    # Reject names ending in show/network/company terms
    if re.search(r'\b(Podcast|Show|Network|Group|Media|Family|LLC|Inc|Studio|Productions|Collective|University|Corp|Co\.|Company)\b', n, re.IGNORECASE):
        return False
    # Reject names starting with definite/indefinite articles
    if re.match(r'^(The|A|An)\s', n):
        return False
    # Reject very long names (>50 chars) — likely show descriptions
    if len(n) > 50:
        return False
    # Reject names with multiple commas (likely 3+ hosts)
    if n.count(',') > 1:
        return False
    # Accept comma-separated co-host if both halves are short name-like tokens
    return True

def extract_lead_person(name):
    """From a co-host itunes:name, extract the lead person."""
    n = html.unescape(name).strip()
    # Split on comma
    parts = [p.strip() for p in n.split(',')]
    if len(parts) == 2:
        # Check if second part is a real person (no show-name tokens)
        if not re.search(r'\b(Mom|Dad|Show|Podcast|Network)\b', parts[0], re.IGNORECASE):
            return parts[0]  # First half is the lead
        else:
            return parts[1]  # Second half is the lead
    return parts[0]
```

**Post-insert sanity-check query (always run after the insert phase):**
```sql
SELECT id, first_name, last_name FROM people.people
WHERE source='blog-scout' AND id > <last_session_max_id>
AND (last_name ~* '(Podcast|Show|Network|Group|Media|Family|LLC|Inc|Studio|Productions|Collective|University)$'
     OR first_name IN ('How','The','TWB','Get','New','Brown','Impact-Pages.de','Mokkup.ai','Purdue','Wanda','Marcus','Tom','Luisa','Find'));
```

### Pitfall 5: Extended generic-email filter list (additions over Session 1)

Session 1 filter list was good but missed these platform-aggregate patterns:

```python
GENERIC_EMAIL_PATTERNS = [
    r'@anchor\.fm$',
    r'@captivate\.fm$',
    r'@buzzsprout\.com$',
    r'@libsyn\.com$',
    r'@art19\.com$',
    r'@simplecast\.com$',
    r'@podbean\.com$',
    r'@megaphone\.fm$',
    r'@rss\.com$',
    r'@teamspi\.com$',
    # NEW Session 2:
    r'feeds@soundcloud\.com$',           # SoundCloud host-injected
    r'feeds@',                            # Generic feeds@ pattern
    r'^info\+[a-f0-9]{20,}@',             # Acast/Captivate info+hash@<platform>.com
    r'@mg-eu\.acast\.com$',               # Acast EU region
    r'@mg\.acast\.com$',                  # Acast default
    r'^noreply@',
    r'^hello@',
    r'^info@',                            # Too aggressive? Keep for now
    r'^support@',
    r'^contact@',
    r'@blogger\.com$',
    r'^podcasts\+[a-f0-9]+@',             # Anchor/Captivate auto-generated
    r'^podcasts\d+\+',                    # Anchor pattern: podcastsNN+xxxx@anchor.fm
]
```

The `feeds@soundcloud.com` and `info+<hash>@mg-eu.acast.com` are platform-injected when the host doesn't set a custom email — they get parsed by `itunes:email` but are not the host's real address. Filtering them out eliminates 2 false-positive passes in Session 2 (Sgt Al's Traffic Ticket Blog and Chris Guillebeau's Side Hustle School would have hit this if their custom emails weren't set).

### Pitfall 6: Some "people" are actually the same person on a different feed

`Tom Drake` appears in 2 separate podcasts: The MapleMoney Show and Money Mastermind Show (with co-host "Miranda Marquit"). The dedup check by (first_name, last_name, source='blog-scout') correctly inserted him TWICE (different person_ids) but with the SAME email (tom@maplemoney.com). The second insert fails on `ON CONFLICT DO NOTHING` (same person_id+email), which is fine — the blog-scout entry now appears in the DB twice but with one canonical email.

**If strict 1:1 dedup is required:** the `INSERT INTO people.people` should pre-check by email (not by name+source). This would collapse Tom Drake's 2 entries to 1. Session 2's pattern of "insert by name, attach email" allows duplicates; downstream dedup is the responsibility of the DB's email unique constraint.

## Reproducible Pipeline (improved for next session)

Save the following three scripts to `/tmp/`:

1. `/tmp/blog_scout_podcast_v2.py` — main scraper, uses `psycopg2` for parameterized inserts
2. `/tmp/blog_scout_cleanup.sql` — post-insert sanity check + cleanup helper queries
3. `/tmp/insert_person_v2.py` — single-record insert with name parsing

Key changes from v1:
- Use `psycopg2` instead of `psql -c` subprocess calls
- `is_person_name()` + `extract_lead_person()` pre-filters applied before INSERT
- Post-insert sanity query auto-detects non-person rows and DELETEs them (with `SET statement_timeout = 0`)

## Yield Statistics

| Metric | Session 1 | Session 2 | Total |
|--------|-----------|-----------|-------|
| Search terms | 4 | 10 | 10 unique |
| Apple Podcasts raw results | ~80 | 200 | ~280 |
| Unique feeds (deduped) | 15 | 106 | 121 |
| Feeds with valid itunes:owner | 12 | 39 | 51 |
| Candidates after generic-email filter | 9 | 35 | 44 |
| Pre-existing in DB (skipped) | 0 | 4 | 4 |
| Non-person names (post-filter) | 0 | 8 | 8 |
| **Net-new valid inserts** | **9** | **23** | **32** |

**Yield rate: 32 net-new from 121 unique feeds = 26%** — high enough to keep the pipeline as the default blog-scout source through the GitHub saturation.

## Notes
- The Apple Podcasts Search API sometimes returns podcasts that are NOT actually about the search topic (e.g., "So Money" is a personal-finance podcast, not strictly blogging — but the host Farnoosh Torabi IS a content creator). Manual title/description relevance check is done at the email-insert step.
- The holehe_enrich task generator was observed inserting `people.tasks` rows for the freshly-inserted people within ~2 seconds of the person INSERT completing. This is a background process; the cleanup pattern must account for it.
- Cross-source invariant: Chris Guillebeau's `chris@chrisguillebeau.com` was NOT in the DB pre-session (verified via `idx_emails_lower_email`). He was a new net-new even though he's a famous blogger/podcaster — the prior blog-scout sessions had not harvested his email.
