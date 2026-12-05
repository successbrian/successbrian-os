---
name: blog-scout-prospecting
description: Find people asking about starting a blog, growing readership, monetizing content across social platforms and blogging forums
tags: [blogging, prospecting, leads, content-creation, monetization]
trigger: "Find people asking about starting a blog, growing readership, monetizing content on blogging platforms"
---

# Blog Scout Prospecting - Blog Coaching Pattern

When targeting bloggers who explicitly offer help services, focus on **blog coaching/resource sites** rather than trying to extract from broad social platforms. These sites explicitly list contact info for their services.

## High-Yield Platform Search Patterns (July 2026)

These queries yielded bloggers with actual contact information:

```
"blogging coach" "contact" "email" "help" "new bloggers"
"blog critique" "contact me" "email" "blogger"
"blog coaching" "blog mentor" "need help"
"I wanna be a blogger help" site:nairaland.com
```

## Effective Platforms for Blog Coaching Leads

| Platform | Why It Works | Search Pattern |
|----------|-------------|----------------|
| Pinterest | Links to personal blogs with contact/about pages | "blogger" "contact me" "about the author" |
| WordPress.com Forums | Users explicitly ask for help | "New blogger - need help" inurl:wordpress.com/forums |
| ProBlogger.net | Blog coaching resources | "blog coaching" site:problogger.com |
| TheSheApproach.com | Blogging coach resources | "blog coach" site:thesheapproach.com |
| BloggingHerWay.com | Newbie help and podcast content | "blog help" site:bloggingherway.com |
| StrayCurls.com | Blog coaching services | "blog coaching" site:straycurls.com |
| MostlyBlogging.com | Blog critique services | "blog critiques" site:mostlyblogging.com |

## Tag Categories for Blog Prospects

```
blog-coach        - Offers coaching services
blogger           - General blogger
monetization      - Seeks income strategies
growth-seeker     - Wants to grow readership
new-blogger       - Recently started
help-seeker       - Actively asking for help
community-leader  - Runs blogging communities
podcast           - Has podcast/content
```

## Database Insertion Template

Use this pattern for blog coaching prospects:

```sql
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('FirstName','LastName','blog-scout',ARRAY['blogger','tag1','tag2'],'new');"
ID=$(psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT id FROM people.people WHERE first_name='FirstName' AND last_name='LastName' ORDER BY id DESC LIMIT 1;")
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.emails (person_id,email,source) VALUES ($ID,'email@domain.com','blog-scout') ON CONFLICT DO NOTHING;"
```

See `references/today-patterns.md` for session-specific examples and contacts discovered.