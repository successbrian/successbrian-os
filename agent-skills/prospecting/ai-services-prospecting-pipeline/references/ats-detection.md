# ATS detection (which recruiting source a company uses) + HN mentions

Two enrichment steps layered on top of the YC company pull. `ats-harvesting.md` covers
HARVESTING jobs once you know a company's Greenhouse/Lever token; THIS file covers DETECTING
which ATS a company uses in the first place (and the "where are they talked about" signal).

## ATS detection — probe JSON APIs with the slug (never HTML)

Given a company slug, detect its recruiting system by probing the JSON endpoints. Use the
JSON APIs ONLY — they return clean 200/404, unlike the HTML pages (see pitfall below).

| ATS | Probe URL | Exists | Not found |
|-----|-----------|--------|-----------|
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/{slug}/jobs` | 200 + `"jobs"` key | 404 `{"status":404,"error":"Job not found"}` |
| Lever | `https://api.lever.co/v0/postings/{slug}?mode=json` | 200 JSON array | 200 `{"ok":false,"error":"Document not found"}` |
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/{slug}` | 200 + `"jobs"` key | 404 `Not Found` |

Order matters: check Greenhouse → Lever → Ashby, return on first hit.

### Pitfall — HTML ATS pages are SPA shells → false positives

`jobs.ashbyhq.com/{slug}`, `{slug}.workable.com`, `{slug}.recruitee.com`, `{slug}.breezy.hr`
return **HTTP 200 with an SPA app shell even for nonexistent companies** (the "not found" is
rendered client-side). Checking `status==200 AND "ashby" in body` will mislabel every company
as Ashby. Verified: a fake slug returned 200 with "ashby" in the shell; DoorDash was wrongly
flagged Ashby until this was caught. **Always use the JSON API endpoints above for existence.**

### Pitfall — slug ≠ ATS token (false negatives)

A company's YC slug is often, but not always, its ATS token. DoorDash (slug `doordash`) 404s
on all three JSON APIs despite clearly using an ATS. So slug-probing has false negatives: a
`None` result means "token differs from slug," not "no ATS." Fallback for misses: fetch the
company's website + `/careers`, `/jobs`, `/about/careers` and grep the HTML/redirects for
`boards.greenhouse.io`, `jobs.lever.co`, `jobs.ashbyhq.com`, `*.workable.com` links.

## HN mentions ("where they're talked about")

Free, no auth: `https://hn.algolia.com/api/v1/search?query={name}&hitsPerPage=3` → `nbHits`
(mention count) + top `hits` (`title`, `url`/`story_url`, `points`, `created_at`). Store
mention_count + top story per company. A fake/unheard-of name returns `nbHits` 0 — use that as
the "no phantom mentions" guard.

## Scripts

- `~/.hermes/profiles/altair/scripts/yc_ats_detect.py` — concurrent (8 workers) slug-probing
  ATS detector; writes `yc_recruiting` (yc_id, ats_type, ats_url, detected_at).
- `~/.hermes/profiles/altair/scripts/yc_hn_mentions.py` — HN mention enrichment;
  writes `yc_hackernews_mentions` (mention_count, top_title/url/points/date).

## Note on the pull scope (supersedes "616" in the older references)

Brian wants **ALL companies logged, not just the 50–200 band**: the pull is the full **6,208**
(`yc_directory_pull.py`, bucketed by `batch` to beat Algolia's 1000-hit cap — see
`references/yc-directory-algolia.md`). team_size becomes a SQL-time filter, not a pull-time one.
