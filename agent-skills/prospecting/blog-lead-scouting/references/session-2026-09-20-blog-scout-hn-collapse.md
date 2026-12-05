# Sep 20, 2026 — Blog Scout HN Collapse Session

## Source State
- Reddit: BLOCKED (403)
- Mastodon: ALL instances DEAD (403)
- GitHub API: DEAD (403 after 2 requests, same as Sep 19)
- HN Algolia profiles: **COLLAPSED** — was ~17% at 10am Sep 19, ~7% afternoon, **~0% by evening** (0/12 profiles checked Sep 19 evening)
- HN story-page mailto: **0/22 across the week** (was 2/5 on Sep 18, 0/8 on Sep 19 day)
- Podcast RSS: times out at 300s in cron
- Web search: ineffective (dictionaries, not blogger profiles)
- About/contact page extraction: **SOLE VIABLE METHOD** — 8/8 when sites accessible

## Results
- 2 new prospects inserted via about page extraction:
  - Giles Thomas (giles@giles.net, id=290743765) — HN story "It's still worth blogging in the age of AI", blog at giltethomas.com/contact
  - Mike van Rossum (askmike@mvr.me, id=290743799) — HN story "Blogging in 2025: Screaming into the Void", blog at askmike.org/about
- Both had NO HN profile emails — HN about pages had them
- Both HN story authors had NO email in their HN profile `about` field

## Key Finding: HN Algolia Collapses Within Same Day
- Sep 19 10am: ~17% yield (5 emails from 30 targeted profile checks)
- Sep 19 afternoon: ~7% yield (3 emails from 40 checks)
- Sep 19 evening: ~0% yield (0/12 profiles checked)
- **Pattern**: HN Algolia can flip from 17% to 0% within 12 hours. Always test with 3-5 profiles before committing cron window.

## Recommendations
- GITHUB_TOKEN needed to restore 5-10 prospects/run via topic:personal-blog queries
- HN Algolia: treat as DEAD until verified yield >5%
- About page extraction: primary method, confirm sites accessible before investing cron window
- Consider Warrior Forum as backup for early-stage bloggers
