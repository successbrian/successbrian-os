# Session 2026-08-26 — Monetization / Readership Repos (cron)

## Strategy
GitHub contributor harvest led (dev.to + core SSG/CMS repos saturated). 8 repos cloned:

| Repo | Category | Depth | Raw authors | Notes |
|------|----------|-------|-------------|-------|
| advplyr/audiobookshelf | media/podcast server | 50 | 130 | **best volume this session** |
| omnivore-app/omnivore | read-later/newsletter | 200 | 88 | 9 at depth=50 → 88 at 200 |
| discourse/discourse | forum/community | 200 | 39 | 16 at depth=50 → 39 at 200 |
| liberapay/liberapay.com | creator donations | 50 | 36 | founder Charly Coste (changaco) |
| wallabag/wallabag | read-later | 50 | 21 | |
| LinkStackOrg/LinkStack | link-in-bio | 50 | 21 | founders Julian Prieber, Justin M. Kimlim |
| opencollective/opencollective | crowdfunding | 50 | 10 | |
| ad-aures/castopod | podcast monetization | 50 | 5 | founder Yassine Doghri |

350 raw → 156 after bot/noreply filter → 145 dedup → 42 net-new → 10 curated inserted.

## New untapped categories (all fresh, good personal-email rates)
- **Link-in-bio** — LinkStackOrg/LinkStack (creator monetization)
- **Creator donations** — liberapay/liberapay.com
- **Podcast monetization** — ad-aures/castopod
- **Media/podcast server** — advplyr/audiobookshelf (130 raw authors, biggest single-repo yield)
- **Read-later/newsletter** — omnivore-app/omnivore (needs --depth=200)

## Repo notes
- `LittleLink/LittleLink` — auth-gated ("could not read Username"), skip permanently.
- `discourse/discourse` + `omnivore-app/omnivore` — thin at --depth=50, bump to 200.
- `sissbruecker/linkding` — solo dev, thin (checked, skipped).

## New filter gaps (durable — apply to future harvests)
- Disposable email domain: `passinbox.com` (drop).
- No-TLD author email: `finn@raspberrypi` (domain has no TLD → drop).
- Repeated-handle name: `kloo kloo` (same word as first+last = handle → drop). Guard: reject when first==last (case-insensitive).
- Fancy-unicode name `ℂ𝕠𝕠𝕠𝕝` (math-letter unicode) — ascii-strip before whitelist check (already handled by ALLOWED regex + `.encode('ascii','ignore')`).

## Schema note (Aug 26)
`people.people.id` column_default is now `nextval('people.people_id_seq')` — the old "no DEFAULT sequence value" pitfall is resolved. Explicit `nextval()` in the INSERT still works and is safe.

## DB IDs
269044342–269044351 (10 prospects, source='blog-scout').

## Insert-script pitfall (minor)
Passing `flags='-t -A'` as a single string into `subprocess.run([...psql..., flags, '-c', sql])` breaks psql with "invalid option -- ' '". Split flags into list items (`.split()` or pass a list). Same for empty flags: omit the element rather than passing `''`.
