# Blogging Niche — GitHub Repo Query Bank (Aug 2026)

## Why This Works for Blogging Leads

Web search (SearXNG/DuckDuckGo) returns ZERO usable results on blog-related queries. Reddit redirects to login. The git clone → commit log → email pipeline is the only productive channel. Blog platform developers build/maintain tools that bloggers use daily — many blog themselves or consult on blogging.

## Proven Blog-Platform Repos

Clone with `--depth 50` for best yield/performance balance:

| Repo | Ecosystem | Yield | Notes |
|------|-----------|-------|-------|
| `gohugoio/hugo` | Static site generator | HIGH — 5+ | Most popular blog SSG. Bjørn Erik Pedersen (lead) |
| `jekyll/jekyll` | Static site generator | HIGH — 8+ | Powers GitHub Pages. Andrew Nesbitt, Ashwin Maroli |
| `Vuedo/vuedo` | Blog platform (Laravel+Vue.js) | HIGH — 6+ | Ahmed Al-Shahawi, Alex Kyriakidis, Miguel Piedrafita |
| `getgrav/grav` | Flat-file CMS | MEDIUM — 3 | Popular with bloggers. Andy Miller (lead) |
| `wp-cli/wp-cli` | WordPress CLI | MEDIUM — 2-3 | Powers millions of WordPress blogs. Alain Schlesser, Pascal Birchler |
| `typecho/typecho` | PHP blog platform | LOW | Mostly qq.com emails — skip unless targeting Chinese market |
| `go-sonic/sonic` | Go blog platform | LOW | Mostly qq.com emails — skip |
| `ghostfolio/ghostfolio` | Blog-aware portfolio | LOW | Mostly noreply |

## Second-Wave Repos (Aug 10, 2026) — HIGH YIELD

38 net-new prospects from 8 fresh repos. Only 1 dupe (Bjorn Lu) across all 8. These are **higher yield than the first wave** — prioritise these when mining fresh blog leads.

| Repo | Yield | Top Contacts |
|------|-------|--------------|
| `rust-lang/mdBook` | 9 | Eric Huss, Guillaume Gomez, Lucas Pickering |
| `withastro/astro` | 7 | Adam Chalemian, Florian Lefebvre, Armand Philippot |
| `getzola/zola` | 6 | Óscar García Amor, Alexander Kireyev, Paul Bunkham |
| `middleman/middleman` | 5 | Thomas Reynolds, Bryan Wilken, Marc Anguera |
| `getpelican/pelican` | 5 | Justin Mayer, Chad Smith, Chris Rose |
| `TryGhost/Ghost` | 3 | Rob Lester, Steve Larson, Troy Ciesco |
| `gatsbyjs/gatsby` | 2 | Sarah Etter, Philippe Serhal |
| `hexojs/hexo` | 1 | Puneet Dixit |

**DB IDs: 235200899–235200936.** Tagged `blogger,developer,content`.

### Still-Untapped High-Value Repos
- `WordPress/WordPress` — massive, worth `--depth 100`
- `publii/Publii` — desktop CMS
- `craftcms/cms` — popular blogging CMS
- `bolt-cms/Bolt` — Symfony-based CMS
- `statamic/cms` — Laravel CMS

## Command Pattern

```bash
cd /tmp
for repo in "gohugoio/hugo" "jekyll/jekyll" "Vuedo/vuedo" "getgrav/grav" "wp-cli/wp-cli"; do
    dname="/tmp/$(echo $repo | tr '/' '_')"
    echo "=== $repo ==="
    git clone --depth 50 "https://github.com/$repo.git" "$dname" 2>&1 | tail -1
    git -C "$dname" log --all --format='%an <%ae>' | sort -u | grep -v 'noreply.github.com' | grep -v 'users.noreply' | grep -v 'bot\|Bot\|\[bot\]' | grep '@' | head -8
done
```

## Email Filter Rules

- **KEEP**: `@gmail.com`, `@outlook.com`, `@proton.me`, `@mac.com`, `@protonmail.com`, custom domains
- **SKIP**: `@qq.com`, `noreply.github.com`, `users.noreply.github.com`, `bot`/`Bot`/`[bot]` names
- **SKIP**: Single-word lowercase handles (e.g., `rjl493456442`, `0xSHKWON`)
- **SKIP**: CI automation names (`merge-script`, `hugoreleaser`, `dependabot`)

## Tag Convention for Blogging Leads

```sql
ARRAY['blogger','content']
```

## Session Results

### Aug 10, 2026 — 38 leads, 38 new
8 fresh repos (Astro, Zola, mdBook, Middleman, Ghost, Pelican, Gatsby, Hexo). 39 candidates, 1 dupe (Bjorn Lu). DB IDs 235200899–235200936. 12 new dev.to tags confirmed dead: storytelling, editing, personalbranding, optimization, freelance, proofreading, journalism, copy, communitybuilding, emailmarketing, audiencebuilding, conversion. See `references/session-2026-08-10.md`.

### Aug 6, 2026 — 12 leads, 11 new
Hugo, Jekyll, Vuedo, Grav, WP-CLI repos + BloggersPassion/contact page. All inserted to `people.people` with source='blog-scout'. See lead-finding-free-sources/references/blog-lead-scout-implementation.md for full roster.
