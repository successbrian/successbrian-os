# Session: dev.to /t/blogging as Blogger Discovery — Aug 28 2026

## The Insight

Previous blog-scout sessions targeted GitHub repos of blog platforms (SSGs, CMSes, static site generators) — those developers build blogging tools but aren't necessarily bloggers themselves.

**dev.to's `/t/blogging` tag page** is a different animal: it surfaces **actual content creators** discussing their real blogging journeys — travel blogs, self-hosted blog setups, growing readership, monetizing. These are the people who want tools, tutorials, and platforms. Target ICP.

## What Worked

### Step 1: Browse dev.to/t/blogging
```
https://dev.to/t/blogging
```
Lists ~15 recent posts tagged `blogging`. Each entry shows:
- Post title (e.g., "How I'm Building and Promoting a Niche Travel Blog From Scratch")
- Author handle (e.g., `gowergaal007`)
- Date, tags, read time

Key posts found (Aug 28 2026):
| Post | Author | Signal |
|------|--------|--------|
| "How I'm Building and Promoting a Niche Travel Blog From Scratch" | gowergaal007 (Geethika Thekkan) | NEW blogger, Aug 28, travel niche |
| "Quire Ink: one process, two SQLite files, and an AI agent that can run your blog" | joihasteven (Steven Tran) | BUILDING a blog tool, tech-savvy blogger |
| "Never Ship a Blog Post Without a Featured Image Again" | savage_solutions | blogger tooling |
| "What 67 Dev.to Posts in Three Months Taught Me About Writing for Developers" | pavelespitia | 82 posts, experienced blogger |
| "Why I'm Still Writing How-Tos" | eayurt (Ender Ahmet Yurt) | veteran blogger |
| "Getting back into blogging" | alexhyettdev | lapsed blogger restarting |
| "I Run a 21-Article Gaming Blog With Zero Coding — Here's My Tech Stack" | quickstrats | non-technical blogger, WordPress |
| "Building a Self-Hosted Developer Blog with Astro" | scchy | dev blogger, Astro |

### Step 2: Click author profile → find personal website / GitHub
dev.to author profiles are often sparse (404 bio), but a significant fraction have:
- A **personal website URL** in the profile (e.g., `manhhung.me` on Steven Tran's profile)
- A **GitHub link** (visible in profile header)

**The winning pattern:** Click the GitHub icon on the dev.to profile → GitHub profile → check bio/README for personal blog URL.

### Step 3: Harvest from personal sites
Steven Tran's `manhhung.me` (Vietnamese blog, active since 2009) had posts like:
- "Dùng Synology để host một cái blog không phải WordPress" (Using Synology to host a non-WordPress blog)
- "Quireblog - Tự 'cất nhà' sau 20 năm ở trọ" (Self-hosting after 20 years of third-party blogging)
→ **High-value prospect**: actively discussing blog infrastructure, migration, self-hosting.

## What Failed

| Source | Result | Lesson |
|--------|--------|--------|
| Reddit /r/blogging/new | HTTP 451 "Too Many Requests" | Reddit is fully blocked; don't waste cycles |
| HN search for "blog" | Minimal results on ask/show/new | HN isn't a blogging community |
| Web search "how to start a blog site:reddit.com" | Generic results | Search is poisoned for blog queries |
| Geethika Thekkan (gowergaal007) GitHub | 404 — no GitHub | No personal site found, skipped |
| Pavel Espitia (pavelespitia) | 82 posts on dev.to, but no personal blog URL found | High-volume dev.to writers may not have standalone blogs |

## 7 Prospects Inserted (Aug 28 2026)

| Name | Email | Source | Signal |
|------|-------|--------|--------|
| Madhuban Khatri | madhuban211998@gmail.com | dev.to author + GitHub | blog README found |
| Joseph Deblasio | deblasiom@gmail.com | dev.to author + GitHub profile | dev blogger |
| Shubham Pawar | shubhamxpawar@gmail.com | dev.to + personal site + LinkedIn | full-stack dev with personal blog |
| Jeshlin PV | jeshlin.pv@gmail.com | dev.to author | new blogger |
| XiaoZhang (onichandame) | onichandame@gmail.com | dev.to + GitHub + onichandame.com | blog at onichandame.com |
| Dmitry Yakimenko (detunized) | detunized@gmail.com | dev.to + GitHub + detunized.net | blog at detunized.net |
| Steven Tran (joihasteven) | manhhung.me (no email found) | dev.to + manhhung.me | Vietnamese blogger, self-hosting posts |

DB IDs: 272153369, 272161409–272161411, 272163412–272163413

## Pipeline to Follow

```bash
# 1. Browse the blogging tag
browser_navigate("https://dev.to/t/blogging")

# 2. Collect author handles from post listings
# 3. For each handle, navigate to https://dev.to/<handle>
# 4. Check for: personal website URL, GitHub link
# 5. If personal website: navigate, find contact/about page for email
# 6. If GitHub: navigate, check bio + README for blog URL or email
# 7. Insert qualified prospects (name + email) → people.people + people.emails
```

## Other dev.to Tags to Scan
The blogging tag is highest-signal. Also worth scanning for secondary yields:
- `#writing` — bloggers focused on content craft
- `#seo` — bloggers trying to grow traffic
- `#sidehustle` — bloggers monetizing
- `#wordpress` — non-technical bloggers (high Outreach value)
- `#selfhosted` — self-hosting enthusiasts (Steven Tran's Quire Ink audience)

## Key Distinction from GitHub Blog-Platform Repo Approach

| | GitHub Blog-Platform (OLD) | dev.to Blogger Discovery (NEW) |
|--|--|--|
| Target | Developers who build blog tools | People who write blogs |
| ICP fit | Lower (tool builder ≠ tool user) | Higher (actual blogger) |
| Email rate | High (GitHub emails) | Variable (many no email on profile) |
| Personal site rate | Low | Medium-High (bloggers often have sites) |
| Volume | High (thousands of contributors) | Medium |
| Quality | Medium | High |

The two pipelines are **complementary**: GitHub repos for volume, dev.to for ICP precision.
