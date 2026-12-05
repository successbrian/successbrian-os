# Blogging Niche — GitHub Repo Query Bank (Aug 8o, 2026)

## Why This Works for Blogging Leads

Web search (SearXNG/DuckDuckGo) returns ZERO usable results on blog-related queries. The git clone → commit log → email pipeline is the only productive supplementary channel when dev.to cross-tag scanning runs thin.

## Proven Blog-Platform Repos

Clone with `--depth 50` for best yield/performance balance:

| Repo | Ecosystem | Yield | Status |
|------|-----------|-------|--------|
| `gohugoio/hugo` | Static site generator | HIGH — 5+ | Previously harvested (Aug 6) |
| `jekyll/jekyll` | Static site generator | HIGH — 8+ | Previously harvested (Aug 6) |
| `Vuedo/vuedo` | Blog platform (Laravel+Vue.js) | HIGH — 6+ | Previously harvested (Aug 6) |
| `getgrav/grav` | Flat-file CMS | MEDIUM — 3 | Previously harvested (Aug 6) |
| `wp-cli/wp-cli` | WordPress CLI | MEDIUM — 2-3 | Previously harvested (Aug 6) |
| `withastro/astro` | Modern SSG (blog-popular) | MEDIUM — 5 | **New** (Aug 8o). Bjorn Lu (bjornlu.dev@gmail.com), Jiwon Yoon, Lazizbek Ergashev, Daedalus, mkismy. 1 net-new to DB. |
| `hexojs/hexo` | Node.js blog framework | LOW — 2 | **New** (Aug 8o). Puneet Dixit (puneetdixit4321@gmail.com), yoshinorin. 1 net-new. |
| `getpelican/pelican` | Python SSG | HIGH — 5 | **New** (Aug 8o). Al Sweigart (asweigart@gmail.com), Emmanuel Ferdman (dupe), Justin Mayer (entroP@gmail.com), Yashas Lokesh. 1 net-new. Best fresh-yield this session. |
| `nuxt/nuxt` | Vue.js framework | LOW — 2 | **New** (Aug 8o). Bochkarev Ivan (ivanx86@gmail.com), Norbiros (norbiros@protonmail.com). 0 net-new (not inserted). |
| `11ty/eleventy` | Static site generator | DEAD — 0 | **New** (Aug 8o). All noreply.github.com — zero personal emails at depth 50. |
| `typecho/typecho` | PHP blog platform | LOW | Mostly qq.com emails — skip |
| `go-sonic/sonic` | Go blog platform | LOW | Mostly qq.com emails — skip |
| `ghostfolio/ghostfolio` | Blog-aware portfolio | LOW | Mostly noreply |

## Command Pattern

```bash
cd /tmp
for repo in "withastro/astro" "hexojs/hexo" "getpelican/pelican" "nuxt/nuxt" "11ty/eleventy"; do
    dname="/tmp/$(echo $repo | tr '/' '_')"
    echo "=== $repo ==="
    git clone --depth 50 "https://github.com/$repo.git" "$dname" 2>&1 | tail -1
    git -C "$dname" log --all --format='%an <%ae>' | sort -u | grep -v 'noreply.github.com' | grep -v 'users.noreply' | grep -v '\[bot\]' | grep -v 'dependabot' | grep -v 'renovate' | grep -v 'Bot' | grep '@gmail.com\|@outlook.com\|@proton.me\|@protonmail.com\|@mac.com\|@hey.com' | head -8
    echo ""
done
```

## Email Filter Rules

- **KEEP**: `@gmail.com`, `@outlook.com`, `@proton.me`, `@mac.com`, `@protonmail.com`, custom domains
- **SKIP**: `@qq.com`, `noreply.github.com`, `users.noreply.github.com`, `bot`/`Bot`/`[bot]` names
- **SKIP**: Single-word lowercase handles (e.g., `rjl493456442`, `0xSHKWON`)
- **SKIP**: CI automation names (`merge-script`, `hugoreleaser`, `dependabot`, `renovate`)

## Tag Convention for Blogging Leads

```sql
ARRAY['blogger','content']
```

## Session Results

### Aug 20, 2026 — 10 net-new from 7 fresh content-adjacent repos (full-history sweep)
Used `git clone --filter=blob:none --no-checkout` (full contributor sweep, no blobs) on 7 untapped repos: `matomo-org/matomo`, `umami-software/umami`, `knadh/listmonk`, `writefreely/writefreely`, `bookstackapp/BookStack`, `statamic/cms`, `craftcms/cms`. 2450 raw authors → 1039 unique-email candidates → 866 net-new → inserted 10. DB IDs: 241521936–241521945.
- **PITFALL:** `listmonk/listmonk` does NOT exist — the real repo is `knadh/listmonk`. Cloning the wrong owner returns "could not read Username" (looks like auth-gating, actually 404).
- Self-hosted analytics (matomo 543 authors, umami 463) and wiki/knowledge-base (BookStack 263) are rich untapped pools, consistent with the mailcow/Audiobookshelf self-hoster-goldmine pattern.
- Still-untapped for next cycle: `outline/outline`, `matomo` org plugins, `bolt/bolt`, `Isso`, `Staticman`, `plausible/community-edition`.

### Aug 25, 2026 — 12 net-new from 6 full-history sweeps
Full contributor sweep (`--filter=blob:none --no-checkout`) on 6 repos: `GetPublii/Publii` (25 committers), `TryGhost/Ghost-CLI` (66), `TryGhost/Casper` (145), `TryGhost/Ghost-Admin` (419), `textpattern/textpattern` (52), `s9y/Serendipity` (90). 797 raw committers → 443 unique valid-email candidates → 46 dupes in DB → 397 net-new → inserted top 12 (score-5 multi-repo Ghost contributors + Publii/Serendipity leads). DB IDs 267378878–267378889.
- **Ghost org is now largely tapped** — Ghost-CLI, Casper, and Ghost-Admin (419 committers, the biggest single pool this round) are mined. Remaining Ghost-org repos (TryGhost/Themes, TryGhost/Ghost-SDK, TryGhost/Headline, TryGhost/Portal) are low-committer-count; only worth it if other niches go dry.
- **Local-part dedup needed before insert:** Hannah Wolfe surfaced as BOTH `erisds@gmail.com` and `github.erisds@gmail.com` — two separate email keys, same person. Group by email local-part (strip trailing `.github`, split on `+`) before inserting to avoid double-inserting one person.
- Still-untapped for next cycle: `matomo-org` plugins, `GetPublii/Publii` re-mine (only 25 committers — low ceiling), `Isso` org siblings, `hugo`/`jekyll` re-mine at deeper depth.

### Aug 24, 2026 — 15 net-new from 7 full-history sweeps
Full contributor sweep (`--filter=blob:none --no-checkout`) on `outline/outline`, `isso-comments/isso`, `eduardoboucas/staticman`, `plausible/analytics`, `bolt/core`, `WordPress/WordPress`, `discourse/discourse`. 1295 raw candidates → 105 dupes → 1190 net-new → inserted top 15 (score-4 personal emails, spread across all 7 repos). DB IDs 262637538–262637552.
- **PITFALL:** `publii/Publii` 404s ("could not read Username") — correct repo is `GetPublii/Publii`.
- `discourse/discourse` is a massive untapped pool (375 score-4 personal emails alone) — worth future re-mines at broader diversity.
- Still-untapped for next cycle: `GetPublii/Publii`, `bolt/bolt` (archived→bolt/core already mined), `Isso` org, matomo plugins, `GetPublii`, `Ghost` org repos, `ghost-org/`, `hugo`/`jekyll` re-mine at deeper depth.

### Aug 8o, 2026 — 2 net-new from GitHub
5 repos cloned (astro, hexo, pelican, nuxt, eleventy). 14 total emails surfaced, 1 dupe (Emmanuel Ferdman), 2 inserted to DB. Best single repo: `getpelican/pelican` (Al Sweigart, asweigart@gmail.com — known Python author).

### Aug 6, 2026 — 12 leads, 11 new
Hugo, Jekyll, Vuedo, Grav, WP-CLI repos + BloggersPassion/contact page.
