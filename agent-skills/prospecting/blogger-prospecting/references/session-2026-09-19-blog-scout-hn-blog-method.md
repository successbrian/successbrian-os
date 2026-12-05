# Blog Scout Sep 19 2026 — HN Algolia + About/Contact Pipeline

## Session Results
- 4 new prospects (Mark Maunder, Matt Mazur, Danny O'Kelley, Bloomca)
- 2 email corrections (Artemi Krymski, Richard Price)
- HN Algolia profile yield: 5/22 (23%) for blog-intent story authors
- Method: HN Algolia Python urllib → HN profile check → blog about/contact page visit

## Key Findings

### HN Handle ≠ Real Name
HN usernames do NOT match real names. dkokelley = Danny O'Kelley (not Kokelley). Always verify via blog about page before inserting.

### HN Algolia Still Viable for Blog-Intent Targeting
5/22 (23%) yield for targeted blog-intent profiles. Contradicts "DEAD" claims — collapse was time-window-specific. Test with 3-5 profiles before committing cron window.

### About Pages That Return 404
markmaunder.com/about AND /contact both 404. HN about field is email source for some bloggers (mark@defiant.com found ONLY via HN profile).

### DB Quality Issues
Existing entries had WRONG emails from other sources:
- Artemi Krymski: artemi.krymski@post.fm (yc_founder_guess) → HN: artemi@krymski.com
- Richard Price: rprice@texasrangers.com (cslb_contractors garbage) → HN: richard@academia.edu

### Source State (Sep 19 2026)
Reddit BLOCKED, Twitter BLOCKED, Mastodon DEAD, GitHub DEAD, HN Algolia WORKING (targeted), blog about pages WORKING.
