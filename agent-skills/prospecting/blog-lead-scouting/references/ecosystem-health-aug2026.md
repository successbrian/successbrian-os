# Ecosystem Health Notes for Blog Lead Scouting

## Ecosystem Health (Aug 10, 2026)

**dev.to is ~98% saturated for blog-related leads.** After 60+ pages scanned across 40+ tags, the yield curve is effectively flat. 12 fresh tags scanned Aug 10 yielded ZERO qualified candidates. Content farms are the only active posters on blog-adjacent tags.

**GitHub blog-platform repos are now the PRIMARY technique** — 38 net-new prospects from 8 fresh repos on Aug 10 with only 2.6% dupe rate. Another 21 from 3 fresh repos on Aug 11 (Jekyll, Docusaurus, Hugo). **Headless CMS repos are a new high-yield category** — 38 net-new from 5 repos on Aug 11c (Strapi 18, Directus 10, Payload 5, Sanity 4, WinterCMS 4) with only 3% dupe rate. **Blog-adjacent categories discovered Aug 11p** — RSS readers (FreshRSS: 7), blog analytics (Plausible: 6), and blog commenting systems (Giscus: 6) are completely untapped with zero overlap to prior SSG/CMS harvests. These are the new frontier as SSG/CMS repos approach saturation. This is 4-5x more productive than dev.to scanning. Lead with GitHub; dev.to cross-tags are a fallback for the ~5 remaining productive tech tags.

## GitHub Repo Yield Table (blog-platform repos)

Clone with `--depth=50`, extract `git log --format='%an|%ae' | sort -u`, filter out bots/noreply/handles.

**PITFALL:** Filter out addresses containing: `noreply`, `users.noreply.github.com`, `dependabot[bot]`, `github-actions[bot]`, `bot`, `CI`, `ci`, `actions`, `github.com`, `devnull`, `null`.

## Headless CMS Yield Breakdown (Aug 11c)
- Strapi: 18 prospects
- Directus: 10 prospects
- Payload: 5 prospects
- Sanity: 4 prospects
- WinterCMS: 4 prospects

## Blog-Adjacent Categories (Aug 11p)
- RSS readers (FreshRSS): 7 prospects
- Blog analytics (Plausible): 6 prospects
- Blog commenting systems (Giscus): 6 prospects

*Note: These reference notes are updated periodically. Core methodology remains in SKILL.md.*