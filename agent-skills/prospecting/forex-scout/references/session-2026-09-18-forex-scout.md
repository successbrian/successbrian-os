# Forex Scout Session — Sep 18 2026

## Results
- **5 NEW prospects inserted** (IDs 290636340-344): DB count 3,402 → 3,407
- All 5 verified via JOIN query (person+email pairs confirmed)
- 3 duplicates skipped (Zeeshan Rajput, Lukas Steinbrecher, Etienne Crete)
- Etienne Crete has 3 DUPE PERSON RECORDS in DB (IDs 288605921, 288656200, 288785163) — same email

## New Prospects
| Name | Email | Source | Verified |
|------|-------|--------|----------|
| Janar Palk | janar.palk@gmail.com | HN Show HN: Forexbook (80pts) + GitHub (chanar, 6 repos confirm) | ★★★★★ |
| Ozan Enginsal | ozanenginsal@gmail.com | HN Show HN: Hikaro trading signals (9pts) + GitHub (3 repos) | ★★★★ |
| Mathieu David | madav@corhofi.com | GitHub: LePotoRico2105/pine-script-strategies | ★★★ |
| Elaine Ou | elaine.ou@gmail.com | HN: Hedge Fund Strategy Generator + GitHub: elaineo | ★★★★ |
| Peter Varcoe | peter@petervarcoe.com | iTunes RSS: Desire To Trade Podcast + petervarcoe.com (active domain) | ★★★ |

## Source Yields
- Reddit r/Forex: DEAD (403/Cloudflare)
- Twitter/X: DEAD (401 Unauthorized)
- YouTube: DEAD (JS-walled)
- HN Algolia: 478K+ hits for "forex"; Show HN: 1,730 hits; resolved 2 real names
- GitHub targeted terms: 50 unique repos found; cloned 14 at depth 50; 3 net-new
- iTunes Podcast RSS: 57 podcasts found; Desire To Trade feed yielded Etienne Crete (already in DB, 3 dupes)

## Key Findings
1. HN story_text as fallback: When target website is dead/404, HN Algolia story_text field contains rich product descriptions (OrynTrade case confirmed real forex product)
2. HN user API resolves real names: hn.algolia.com/api/v1/users/{username} returns bio/name even when GitHub absent
3. Podcast RSS cross-pollination: Desire To Trade feed contained 60+ emails from guests across multiple trading podcasts
4. ymaini (OrynTrade): HN account exists, GitHub no repos, site 404. Startup likely failed.
5. public.second_brain table does NOT exist in people_unified DB — SOUL.md reference stale
6. Duplicate cleanup needed: Etienne Crete has 3 person records with same email

## Sources Used
- HN Algolia API (Show HN + general search)
- GitHub API (search + user profiles + commits)
- iTunes Podcast RSS API
- Direct clone + git log email extraction (14 repos)
