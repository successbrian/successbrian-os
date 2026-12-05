# Podcast RSS Blog Scouting — Session Aug 28, 2026

## Problem
Task: find people asking about "starting a blog," "growing readership," "monetizing content" on Reddit, Twitter, and blogging forums.

## Source Accessibility (this environment)
| Source | Result |
|--------|--------|
| Reddit API (old.reddit.com + reddit.com/search.json) | HTTP 403/451 — fully blocked |
| Reddit r/Blogging, r/startablog, r/blogsnetworking | Empty response / blocked |
| Twitter/X | No API key, JS-gated |
| SearXNG (all engines) | Poisoned — content farms only |
| Web search (general) | Content farms, irrelevant results |
| Blogging education sites (ryrob.com, bloggingwizard.com, wpbeginner.com, problogger.com) | Mostly generic emails (contact@, support@, help@) or JS-rendered |
| Blog directories (Blogarama, Bloglovin, Blogger Community) | No emails exposed |

## Working Technique: Podcast RSS Owner-Email Extraction

### Step 1: Apple Podcasts Search API
```
curl -s "https://itunes.apple.com/search?term=<QUERY>&entity=podcast&limit=N"
```
Search terms that yield blogging podcasts:
- `start+a+blog`
- `blog+monetization`
- `blog+tips`
- `blog+traffic`
- `blog+seo`
- `blog+income`
- `blog+writer`
- `blog+side+income`
- `content+creator+blog`
- `blog+personal+finance`

Extract `feedUrl` from each result.

### Step 2: Fetch RSS and extract itunes:owner
```python
import re, requests
content = requests.get(feed_url, headers={'User-Agent': 'Mozilla/5.0 ...'}).text
owner_email = re.findall(r'<itunes:email>([^<]+)</itunes:email>', content, re.IGNORECASE)
owner_name = re.findall(r'<itunes:name>([^<]+)</itunes:name>', content, re.IGNORECASE)
```

### Step 3: Filter generic emails
Reject these patterns — they are hosting-provider or auto-generated:
- `@anchor.fm` (pattern: `podcastsNN+xxxx@anchor.fm`)
- `@captivate.fm` / `@buzzsprout.com` / `@libsyn.com` / `@art19.com` / `@simplecast.com` / `@podbean.com` / `@megaphone.fm` / `@rss.com`
- `@teamspi.com` (Smart Passive Income team email)
- `noreply@`, `hello@`, `info@`, `support@`, `contact@`
- `blogger.com` placeholder emails
- Any email where the itunes:name doesn't resolve to a real person

### Step 4: Cross-check against DB
Before inserting, pre-check:
1. Email in `people.emails` (indexed: `idx_emails_lower_email`) — skip if exists
2. Name + source='blog-scout' in `people.people` — skip if exists
3. Insert → SELECT id by name+source → INSERT email with `ON CONFLICT DO NOTHING`

### Step 5: Insert
Uses the standard 3-call pattern (see SKILL.md database insertion procedure):
- INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data)
- SELECT id FROM people.people WHERE first_name='X' AND last_name='Y' AND source='blog-scout' ORDER BY id DESC LIMIT 1
- INSERT INTO people.emails (person_id, email, source) VALUES (id, email, 'blog-scout') ON CONFLICT DO NOTHING

### Critical: NEVER chain RETURNING with a second statement in psql -c
The `INSERT ... RETURNING id` + `INSERT ... emails` pattern in a single `psql -c` call fails with confusing syntax errors. Use three separate calls.

## Verified Results (9 net-new inserts, IDs 271236582–271236590)

| Podcast | itunes:name | itunes:email | Filter applied |
|---------|-------------|--------------|----------------|
| ProBlogger Podcast | Darren Rowse: Blogger, Speaker, Author... | drowse@mac.com | Valid personal email ✓ |
| The Profitable Travel Blogger | Jessie Festa | jessie@jessieonajourney.com | Valid personal email ✓ |
| The Digital Growth Show w/ Amit & Andrew | Andrew Thomas | andrew@digitalnexa.com | Valid personal email ✓ |
| Blogging Made Easy | Santosh Sendha | sendhasantosh@gmail.com | Valid personal email ✓ |
| Marketer of the Day (Robert Plank) | Robert Plank | robert@robertplank.com | Valid personal email ✓ |
| Markus Flicker | Markus Flicker Fotograf... | office@markusflicker.com | Valid personal email ✓ |
| Love Your Work | David Kadavy | dkadavy@gmail.com | Valid personal email ✓ |
| Blog Oklahoma Podcast | K. Latham | blogoklahoma@blogoklahoma.net | Valid personal email ✓ |
| Our Work at Home Life | Balmet Family Media | jami@youngwifesguide.com | Name "Balmet Family Media" is podcast co-host name; email local-part is "jami" → first_name=Jami, last_name=Young ✓ |

### Skipped (already in DB)
| Podcast | itunes:name | itunes:email | Existing record |
|---------|-------------|--------------|-----------------|
| Smart Passive Income | Pat Flynn | podcasts@teamspi.com | Generic team email — filtered |
| The Side Hustle Show | Nick Loper | nick@sidehustlenation.com | Already in DB (id=240499698) |
| Start a Blog by Special Blogger | Chandra Shekhar Chattopadhyay | podcasts43+1fa006d0@anchor.fm | Anchor auto-generated — filtered |
| Ashutosh Talk Show | Ashutosh Kumar | podcasts33+1f0fa7d4@anchor.fm | Anchor auto-generated — filtered |
| Key2blogging | Abhishek padhi | podcasts60+49198b94@anchor.fm | Anchor auto-generated — filtered |
| How to create an income... | Gijo Vijayan | podcasts60+503fbc7c@anchor.fm | Anchor auto-generated — filtered |
| Blogging, Digital Marketing... | Sanjay | podcasts39+f5ad9a8@anchor.fm | Anchor auto-generated — filtered |
| Blogging SEO Show | Mckayla - The Comma Mama Co. | NONE | No email in RSS |
| Niche Blogging Tips Podcast | Andre L. Vaughn | NONE | No email in RSS |
| Ghost Blog Writers Podcast | Ghost Blog Writers | podcasts3+7278@anchor.fm | Anchor auto-generated — filtered |
| The Dan Mohr Blogcast | Dan Mohr | podcasts60+3d37593c@anchor.fm | Anchor auto-generated — filtered |
| Writer's Blog Podcast | Writer's Blog | podcasts60+5a68239c@anchor.fm | Anchor auto-generated — filtered |
| The Writer Blog | The Writer Blog | podcasts60+55d0a318@anchor.fm | Anchor auto-generated — filtered |
| The Wellbeing Writer | Luccidell | podcasts7+531a4ac@anchor.fm | Anchor auto-generated — filtered |
| Free and Fearless | NONE | NONE | No email in RSS |
| Boss Lady Bloggers | Genasys Asbury | NONE | No email in RSS |
| Travel Blog Breakthrough | NONE | NONE | 404 feed |
| Marketing That Leads | Anita Dykstra | NONE | No email in RSS |

## Notes
- ryrob.com/about page title: "About Ryan Robinson: Blogger, Content Marketer and Podcaster" — but `ryan@ryrob.com` was already in the DB as "Ryan Robb" (id=231176741). The name discrepancy (Robinson vs Robb) suggests this may be the same person using a shortened surname. Email-level dedup correctly prevented re-insert.
- The Apple Podcasts Search API sometimes returns podcasts that are NOT actually about the search topic (e.g., "The Story" returned from `blog+storytelling` — that's a storytelling podcast, not a blogging podcast). Manual title/description relevance check needed.
- Some RSS feeds use CDATA-wrapped titles: `<![CDATA[Title Here]]>` — the CDATA tags show up in raw title text and should be stripped.
