# Blog Scout Session 2026-08-30 — Podcast RSS with 68 Fresh Niche Terms

**Date:** Aug 30, 2026
**Script:** `scripts/blog_scout_task_run.py`
**Trigger:** Scheduled cron job (blog-scout profile)

## Summary

Ran enhanced podcast RSS pipeline with 68 search terms targeting blog creation, growth, and monetization. Fresh niche terms (adjacent communities) restored yield after core pool saturation.

## Metrics

| Metric | Value |
|--------|-------|
| Search terms | 68 |
| Podcast feeds found (raw) | 924 |
| Unique feeds after dedup | 748 |
| RSS feeds fetched (parallel, 20 workers) | 748 |
| itunes:owner candidates extracted | 545 |
| Prospects inserted | 22 |
| Non-person rows cleaned (UPDATE status='bad') | 12 |
| **Final verified bloggers** | **10** |

## Search Terms Used (68)

### Core Blog Topics (19)
- start+a+blog, blog+monetization, blog+tips, blog+traffic, blog+seo
- blog+income, blog+writer, blog+side+income, content+creator+blog
- blog+personal+finance, blog+growth, make+money+blogging
- affiliate+marketing+blog, blog+traffic+growth, content+marketing+blog
- blogging+for+beginners, how+to+blog, passive+income+blog
- profitable+blog, niche+blog

### Fresh Niche Terms — Adjacent Communities (38)
- writing+community+blog, freelance+writing+blog, copywriter+podcast
- content+strategy+podcast, blog+coach+podcast, newsletter+creator
- substack+creator, indie+hacker+blog, build+in+public+blog
- creator+economy+podcast, personal+branding+podcast
- thought+leadership+blog, ghost+writer+blog, email+marketing+blog
- social+media+blogger, ai+content+creator+blog, blogging+tools+podcast
- headless+cms+blog, indie+web+blog, weblog+community
- blogging+journey+podcast, blogging+mistakes, blog+burnout+podcast
- creator+life+podcast, blogger+interviews, writing+podcast
- writers+on+writing, digital+storytelling+blog, youtube+to+blog
- creator+interview+show, blog+seo+tips, blog+business

### Lifestyle / Niche Bloggers (11)
- travel+blogger, food+blogger, mom+blogger, fitness+blogger
- tech+blogger, digital+nomad+blog, solo+entrepreneur+blog
- personal+brand+blog, blogger+lifestyle, content+strategy+blog
- blog+2025, blog+tips+2025

### Monetization-Specific (4)
- affiliate+blog, ad+blog+monetization, blog+sponsorship, blog+revenue

## Filter Performance

| Filter | Count Skipped |
|--------|---------------|
| generic_email | 203 |
| dup_email (cross-source) | 170 |
| non_person_name | 149 |
| invalid_email_format | 1 |
| **Total skipped** | **523** |

## Final 10 Verified Prospects

| ID | Name | Email | Podcast | Status |
|----|------|-------|---------|--------|
| 280857172 | Mike Allton | mike.allton@agorapulse.com | Partnership Unpacked | enriched |
| 280857168 | Jonathan Ronzio | jonathan@exploreinspired.com | The Stokecast | enriched |
| 280857167 | Sarah Layton | slayton.office@gmail.com | Wildly Creative Women Podcast | enriched |
| 280857164 | Lori Bumgarner | lorib@yourpassioninlife.com | paNASH blog | enriched |
| 280857163 | Jen Barkan | olivia@doyouconvert.com | Online People Talking | enriched |
| 280856158 | Jered Robinson | growmyetsyshop@gmail.com | Grow My Etsy Shop | enriched |
| 280856157 | Gen Furukawa | gen@supermarketers.ai | SuperMarketers.ai | enriched |
| 280856156 | Marion Roach Smith | mroachsmith2@gmail.com | QWERTY: Writers Podcast | new |
| 280856154 | Molly Beer | mbeer@wgaeast.org | OnWriting (WGA East) | enriched |
| 280856153 | Dario Cavada | dario.cavada.lab@gmail.com | Creative Writing Podcast | enriched |

## 12 Rows Cleaned via `UPDATE status='bad'`

| ID | Name | Reason |
|----|------|--------|
| 280856155 | Boardwalk Audio | Show name, not person |
| 280856159 | Kelton Reid | Network email (thepodglomerate.com) |
| 280857160 | Fabi & Simon | Co-host duo, generic podcast@ email |
| 280857161 | Joel Kahn | Doctor/medical, not blogger |
| 280857162 | Let's Talk Insurance | Business name |
| 280857165 | Val "The Voice" Johnson | Handle/brand name |
| 280857166 | Frontier Marketing Co. | Company, junkmail@ email |
| 280857169 | Chelsey & Stephen Diaz | Co-host duo |
| 280857170 | Bobby Hoyt & Mike Yanda | Co-host duo, Team@ email |
| 280857171 | Jeff Rose | Financial advisor (CFP) |
| 280857174 | Tara Humphrey | Healthcare admin email |
| 280857173 | Christina McEvoy | Borderline, marked bad on review |

## Key Learnings

1. **Fresh niche terms restore yield** — 68 terms covering adjacent communities (freelancing, newsletter, indie hacker, creator economy, AI content, headless CMS, weblog community) produced 10 verified bloggers when core terms were saturated.

2. **UPDATE status='bad' is the correct cleanup pattern** — avoids FK cascade timeouts on 209M-row table with 4+ child tables (people.tasks, people.emails, people.pipelines, people.addresses, personal_connections). DELETE requires `SET statement_timeout = 0` and still does sequential scans.

3. **Podcast RSS is NOT exhausted** — it requires term rotation to adjacent communities. Core pool: 55/56 valid prospects already in DB. Fresh niche terms: 10 net-new in one run.

4. **HN blog scout (blog_scout_hn.py) timed out at 300s** — supplementary only. Phase 2 contact scraping generates organizational junk (Fidelity HR pages, etc.).

5. **GitHub topic search (blog_scout_topic_search_v3.py) timed out at 300s** — repo pool saturated for blog-scout, all contributors already in DB.

6. **blog_scout_task_run.py is the current working podcast RSS script** — parallel fetching (20 workers), parameterized queries, proper filtering, FK-safe inserts with per-candidate ON CONFLICT.

## Verification Queries

```sql
-- View final verified prospects
SELECT p.id, p.first_name, p.last_name, p.status, e.email, 
       p.extra_data->>'podcast_title' as podcast_title
FROM people.people p
JOIN people.emails e ON p.id = e.person_id
WHERE p.source='blog-scout' AND p.id >= 280856150 AND p.status != 'bad'
ORDER BY p.id DESC;

-- Check cleanup
SELECT p.id, p.first_name, p.last_name, p.status, e.email
FROM people.people p
JOIN people.emails e ON p.id = e.person_id
WHERE p.source='blog-scout' AND p.id >= 280856150 AND p.status = 'bad';
```