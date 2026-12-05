# GitHub Repository Yield Tables for Blog Lead Scouting

## GitHub Repo Yield Table (blog-platform repos)

Clone with `--depth=50`, extract `git log --format='%an|%ae' | sort -u`, filter out bots/noreply/handles.

**PITFALL:** Filter out addresses containing: `noreply`, `users.noreply.github.com`, `dependabot[bot]`, `github-actions[bot]`, `bot`, `CI`, `ci`, `actions`, `github.com`, `devnull`, `null`, `(none)` (local machine hostnames that leak through in some repos like Nikola).

**PROVEN TECHNIQUE:** 
- Jekyll/Docusaurus/Hugo: 21 net-new prospects from 3 fresh repos (Aug 11)
- Headless CMS (Strapi/Directus/Payload/Sanity/WinterCMS): 38 net-new from 5 repos (Aug 11c)
- Blog-adjacent categories: RSS readers (FreshRSS: 7), analytics (Plausible: 6), commenting (Giscus: 6) - Aug 11p
- This is 4-5x more productive than dev.to scanning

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

*Note: Yield tables updated periodically. Core filtering methodology remains in SKILL.md.*