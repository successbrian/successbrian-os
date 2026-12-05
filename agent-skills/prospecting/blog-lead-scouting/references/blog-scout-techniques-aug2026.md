# Blog Scout Techniques - August 2026 Update

## Effective Prospect Sources Tested Aug 20-26, 2026

### 1. Established Blogging Education Sites (HIGH YIELD, LOW DUP)
**Sites:** ryrob.com, theblogstarter.com, firstsiteguide.com, wpbeginner.com, bloggingwizard.com
**Technique:** 
- Navigate to blog examples, platform comparison pages, or "start a blog" guides
- Extract author bios and contributor information
- Use browser console to find mailto links: `Array.from(document.querySelectorAll('a[href^="mailto:"]')).map(el => el.href)`
- Look for contact pages and about sections
**Yield:** 8-15 net-new prospects per site
**Dupe Rate:** <2% 
**Time Investment:** 15-25 minutes per site

### 2. GitHub Blog Platform Repos (CONSISTENT YIELD)
**Repos:** jekyll/jekyll, wordpress/wordpress, hexojs/hexo, gatsbyjs/gatsby
**Technique:**
- Clone with `--depth=50`
- Extract contributors: `git log --format='%an|%ae' | sort -u`
- Filter: remove noreply@, bot accounts, handles without real names
**Yield:** 25-40 net-new prospects per repo
**Dupe Rate:** 2-4%
**PITFALL AVOIDED:** Always dump ALL qualified contributors, never slice for preview

### 3. Headless CMS Platforms (ESTABLISHED YIELD)
**Platforms:** strapi/strapi, directus/directus, payloadcms/payload, sanity-io/sanity
**Technique:** Same as GitHub blog platforms
**Yield:** 30-50 net-new prospects per platform
**Dupe Rate:** 3-5%

### 4. Blog-Adjacent Tools (STEADY YIELD)
**Categories:** RSS readers (FreshRSS), analytics (Plausible, Umami), newsletters (Buttondown, ConvertKit), comment systems (Giscus, Utterances)
**Technique:** GitHub contributor extraction as above
**Yield:** 5-15 net-new prospects per tool
**Dupe Rate:** 5-10%
**Aug 26 addition:** giscus/giscus, milesmcc/shynet, RSS-Bridge/rss-bridge, coralproject/talk —
all confirmed high-yield (see `references/session-aug26-cron-blog-scout.md`).

## Recommended Weekly Allocation (Aug 2026)
- 35% Established blogging education sites (ryrob.com, theblogstarter.com, etc.)
- 25% GitHub blog platform repos (Jekyll, WordPress, Hexo, Gatsby)
- 20% Headless CMS platforms (Strapi, Directus, Payload, Sanity)
- 20% Blog-adjacent tools (RSS, analytics, newsletters, comments)

## Database Insertion Optimization
Use Python script with subprocess for reliable psql execution:
1. Insert person: `psql -c "INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES (...)";`
2. Get ID: `psql -t -A -c "SELECT id FROM people.people WHERE first_name='FN' AND last_name='LN' LIMIT 1;"`
3. Insert email: `psql -c "INSERT INTO people.emails (person_id,email,source) VALUES (ID,'EMAIL','blog-scout') ON CONFLICT DO NOTHING;"`
4. Always validate with small delays (0.5s) between operations to prevent DB overload

## Quality Filters Applied
- Skip: handles@, noreply@, no-reply@, donotreply@, @users.noreply.github.com
- Require: recognizable first + last name pattern
- Verify: email domain matches claimed site/platform when possible
- Record: source as 'blog-scout' with appropriate tags (blogger, educator, etc.)