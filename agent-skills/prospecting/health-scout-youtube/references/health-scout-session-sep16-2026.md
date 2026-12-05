# Health Scout — Sep 16, 2026 Session

## Channel Performance (post-saturation update)

| Channel | Queries | Raw Leads | Curated | New to DB | Rate |
|---------|---------|-----------|---------|-----------|------|
| Apple Podcasts API | 15 | ~30 | ~10 | 3 | 0.2 new/query |
| GitHub API | 5 | ~15 | ~6 | 0* | 0.0 new/query |
| **Total** | **20** | **~45** | **~16** | **6** | **0.30 new/query** |

*GitHub leads from this session were inserted by parallel ai-scout agent (source='ai-scout'), not health-scout.

## New Leads Inserted (6)

| Name | Email | Sub-source | Quality |
|------|-------|-----------|---------|
| Jaclyn London (RD) | jaclyn@jaclynlondonrd.com | Apple Podcasts RSS | ✅ Verified |
| Amber Fischer | amberfischernutrition@gmail.com | Apple Podcasts email-infer | ✅ Verified |
| Courtney Swan | thestockcropper@gmail.com | Apple Podcasts RSS | ⚠️ Gmail |
| Tony Marianna | fitnesstuffpod@gmail.com | Apple Podcasts RSS | ⚠️ Gmail |
| Jolene Brighten (ND) | partnerships@drbrighten.com | Apple Podcasts RSS | ⚠️ Role email |
| Eva Gamlem | podcasts@theaxis.io | Apple Podcasts RSS | ⚠️ Role email |

## Rejected (8)

Show/brand names: Project Sleep, Molly Nutrition, Biohacker Babes, Let's PCOS, Behind Knife
Name/email mismatches: Tara LaFerrara/emily@, Kim Constable/kerry.nevins@, John Pilon/johnbarban@
Credential-as-name: Amber LDN (LDN is credential, not surname)

## Cron Mode Findings

- **Direct site scrape failure**: 15 curated health-coach sites (drbarbardietitian.com, drweitz.com, draxe.com, drhyman.com, etc.) returned 0 emails. Sites use Cloudflare/JS rendering that blocks cron scrapers.
- **Apple Podcasts saturation deepening**: Rate dropped to ~0.2 new/query from 0.6 benchmark (Sep 15). Use extended term lists (27+ terms) only after exhausting primary terms.
- **Postgres connection**: `-h /var/run/postgresql` socket fails in cron; use `-h 127.0.0.1` with `PGPASSWORD` env var.
- **psycopg2 import scoping**: When `db_connect()` is defined at module level but `psycopg2` is only imported inside `main()`, NameError occurs. Fix: import psycopg2 inside `db_connect()` or at module top.
- **Name validation gap**: Show names like "Molly Nutrition", "Project Sleep" pass NAME_RE but are not people. Need NAME_STOP additions or email-domain cross-check.

## Reddit/Twitter/Forums Status

Confirmed blocked in cron mode (Sep 16, same as Sep 15):
- Reddit: login wall, old.reddit.com returns non-JSON redirects
- Twitter/X: rate-limited, login required
- Health forums: Cloudflare bot detection
- Web search: returns only WebMD/Mayo/Wikipedia institutional results

**Use Apple Podcasts API + GitHub API exclusively in cron mode.**
