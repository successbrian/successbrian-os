---
name: public-email-lead-harvesting
description: "Use when harvesting qualified leads from public RSS sources."
version: 1.0.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Public Email Lead Harvesting

Harvest qualified leads (real **full_name + real email**) at a 90–100% email rate from public
structured sources — no auth, no enrichment. This is the highest-yield lead-gen method in the
stack. Contrast with bot-walled SearXNG web search (0 results) and NPI API dumps (0% email):
those produce row volume but zero contactable leads.

## Why these sources work
Podcast RSS feeds and government/licensing registries publish owner/applicant contact emails
in plain structured data (XML or JSON) because compliance (Apple Podcasts submission) or
public-record law forces them to. The email is the *actual* owner/applicant email, not a guess.

## Method 1 — Podcast RSS via iTunes Search API

```
GET https://itunes.apple.com/search?term=<niche>&entity=podcast&limit=25
```
Returns JSON `results[]` with `feedUrl`, `collectionName`, `artistName`, `trackViewUrl`.
For each `feedUrl`, fetch the RSS and extract the host email from, in priority order:
1. `<itunes:owner><itunes:email>` (+ `<itunes:name>` for the person name)
2. `<managingEditor>` — often `email (Name)` or `Name <email>`
3. `<author>` / `<itunes:author>`, else a bare email regex over the whole XML.

Filter junk: `@example.com`, `no-reply`, and podcast-host domains
(`@anchor.fm @simplecast @transistor @buzzsprout @libsyn @podbean @spreaker @megaphone @apple.com @google.com`).

**Runner script** (rotate niches each cycle): `~/.hermes/profiles/altair/scripts/general_scout_podcast_scrape_0821.py`
**Convention (corrected Aug 25):** the live cron does NOT create dated copies — it re-edits the
0821 script's `TERMS` list **in place** before every run. The 0824d/0825 dated copies with
`clean_name()`/`BRAND_WORD_RE` are reference implementations, not what runs; the simple 0821
script is the live runner, so expect ~25–30% brand/org `full_name` rows on fresh niches (normal,
not a bug). **Edit TERMS to fresh niches before every run** — re-running the same niches returns
~0 net-new (dedup guard). Pick from the "Untouched" list in `references/niche-rotation-log.md`
and append the run's niches + result to that log when done. Fresh-niche yield benchmark:
0825-inplace-F hit **392 inserts from 652 feeds (60%)** — the best single-run yield to date —
using equine/animal, wellness/bodywork, sports/outdoor, medical-equipment, health-coaching,
creative-healing, home-building, and food/venue sub-niches.
After editing TERMS, run `scripts/verify_podcast_scrape.py` (ad-hoc check: module imports,
TERMS unique/non-empty, RSS owner-email parse, platform filter, live iTunes probe) before
launching the full scrape.

### managingEditor name parsing (the bug that cost data quality)
The real RSS convention is `email (Name)`. Naive `t.split('(')[0]` returns the *email* as the
name. Correct approach — strip the email first, then remove `() <> []` delimiters and collapse
whitespace so BOTH `Name (email)` and `email (Name)` parse:

```python
rest = " ".join(re.sub(r"[()<>\[\]]", " ", EMAIL_RE.sub("", text)).split())
```

### author-path `Name <email>` pollution + junk-override (fixed 0824d)
Two more bugs in the old ElementTree extractor (fixed in `0824d`, inherit from it):
1. `<author>John Smith <john@gmail.com></author>` — the old `author.split('(')[0]` only handled
   parens, so `Name <email>` left the email string in `full_name` (8 polluted rows in 0824d).
   Fix: run the SAME `EMAIL_RE.sub("")` + `[()<>\[\]]` cleanup on the author text as on
   managingEditor (extract the `clean_name()` helper).
2. A junk author email (`no-reply@anchor.fm`) OVERRODE an already-found valid
   managingEditor/owner email, then got nulled by the junk filter → valid lead dropped. Fix:
   collect candidates in priority order `itunes:owner > managingEditor > author`, apply the junk
   filter to EACH, and take the first non-junk email.

Reference implementation: `general_scout_podcast_scrape_0825.py` (newest — inherits the
0824d `is_ok_email()` + `clean_name()` + candidate-priority list, and adds `fetch_itunes()`
retry/backoff, a word-bounded `BRAND_WORD_RE`, and an extended `ROLE_RE`). 0824d is the prior
baseline. Concrete regexes + retry pattern (copy-paste for the next dated copy):
`references/podcast-rss-filters-and-ratelimit.md`.

### artistName fallback pollutes full_name ~30% on brand-heavy terms (fixed 0825)
When a feed has NO `itunes:owner` name, falling back to `clean_name(artistName)` grabs the
first two words of a **brand** artistName (e.g. "Pump Court", "Alpha Aesthetics", "Tea Shop",
"Vortex Optics") and writes them as `full_name`. The old "expect ~1-2% audit" figure holds for
person-name-heavy terms but jumps to ~25-30% on fresh niche terms where podcasts are branded.
On the 0825 run: 190 raw → 54 (28%) were brand/org/role rows. Mitigations:
1. Extend `ROLE_RE` to cover role emails (`social@`, `content@`, `socialmedia@`,
   `cogeditorial@`, `podcast@`, `instagram@`, `falecom@`, `bc@`) — these are NOT personal.
2. Prefer `itunes:owner` name; only trust `artistName` if it's 2 clearly-name-like words.
3. Source-level brand filter: a word-bounded `BRAND_WORD_RE` (`\b(aesthetics|contractor|equity|angels|optics|...)\b`)
   rejects names containing brand/org indicator words. Word boundaries are ESSENTIAL — a bare
   `shop` substring would wrongly kill the surname "Bishop". Verify empirically that real names
   (Tracy Jepson, Sanjay Bhojraj, Robert Bishop) still pass while brand names (Pump Court, Vortex
   Optics, Serengeti Angels, Top Contractor) are rejected. Leave genuinely-ambiguous two-word
   pairs ("Way Back") to post-insert cleanup — both words are real surnames.
4. Post-insert cleanup: mark brand/org rows `status='bad'`; repair `full_name` when the notes
   string explicitly names the person (`Dr. X`, "with X Y", "| X Y"). Cleanup script:
   `general_scout_podcast_cleanup_0825.py` (FIX dict + BAD id list, wrapped in `main()` so
   importing it never re-runs the UPDATEs).

## Method 2 — STR / license registries (ArcGIS FeatureServer)

City/county short-term-rental and professional-licensing registries publish applicant names +
emails via public ArcGIS FeatureServer REST endpoints:

```
GET .../FeatureServer/0/query?where=1=1&outFields=*&returnGeometry=false&resultOffset=<n>&resultRecordCount=1000&f=json
```

Working example rates (90–100% email): `mpls_rental_licenses` (6.8K @ 90%),
`clear_creek_str` (151 @ 98.7%), `louisville_str` (502 @ 93.5%), `orlando_str` (352 @ 95.4%),
`nola_noncom_str` (1,060 @ 100%), `dc_notary_dir` (100%), `lslbc_la_contractors` (99.9%).
Reference scrapers live in `~/.hermes/profiles/vera/scripts/*_deploy.py` (the clear-creek one is
the cleanest template: name normalization + role-email filter + batch insert).

### Socrata open-data portals (second registry class, proven Aug 25)
Many city/state registries are Socrata sites with a JSON REST API — no ArcGIS needed. Two
datasets are proven at **100% email** and already harvested (keep as periodic delta checks):

| Dataset | Endpoint | Email field | Name field | Row limit | Net-new on first run |
|---|---|---|---|---|---|
| New Orleans STR licenses | `https://data.nola.gov/resource/2ei9-wqw2.json` | `operator_email` | `owner` / `operator` | 2,000 | 63 (drained — 0 on re-run) |
| New Orleans STR Permit Applications | `https://data.nola.gov/resource/en36-xvxg.json` | `contact_email` | `contact_name` | 5,000 | **572** (highest-yield) |
| Texas Notary Public Commissions | `https://data.texas.gov/resource/gmd3-bnrd.json` | `email_address` | `first_name` + `last_name` | 5,000 | 0 (all dupes — 571K master, pre-harvested) |
| Illinois Asbestos Contractors | `https://data.illinois.gov/resource/kt5u-9dcu.json` | `email` | `contractor_name` | 2,000 | 0 (already harvested) |
| Oregon notary commissions | `https://data.oregon.gov/resource/m934-wp3t.json` | `email_address` | `name_as_shown_on_your_notary` | 2,000 | 38 (drained — 0 on re-run) |

Socrata query patterns: `?$limit=1200`, `?$select=count(1)`, `?$where=operator_email is not null`
(URL-encode the `$where`). Sources used: `general-scout:nola-str`, `general-scout:or-notary`,
and `general-scout:licensing-board` (covers all 5 datasets above).
**Delta-scrape pattern:** fetch all rows, load existing emails from the DB
(`WHERE source LIKE '%nola%'` etc.), insert only unseen emails with the standard
`WHERE NOT EXISTS` guard. Once a registry is drained, re-runs correctly return 0 net-new —
that is the dedup guard working, not a failure. Reusable delta script:
`scripts/registry_delta_scrape.py`. **Runner script** for the full Socrata sweep (5 datasets,
pagination via `$limit`/`$offset`, role-email filter, batch insert with dedup guard):
`general_scout_licensing_str_scrape_0826.py` (`/home/successbrian/scripts/`). The script caps
each dataset at a `row_limit` (5,000 for TX notary + NOLA STR apps, 2,000 for IL/Oregon/NOLA
STR licenses) and applies both in-memory and server-side dedup — once a dataset is drained,
re-running returns 0 net-new (dedup guard working, not a bug; confirmed on the 0826 run where
4 of 5 datasets returned 0 and NOLA STR Applications yielded 572). See
`references/licensing-board-0826-results.md` for the full per-dataset yield table + connection
tip (override `PGUSER=successbrian` when the system-wide `PGUSER=memory_writer` env var causes
peer-auth failures in psql).

**Discovery caveats (learned the hard way):** the Socrata catalog API
(`api.us.socrata.com/api/catalog/v1?q=...`) returns dataset IDs but its `columns` array is
usually EMPTY, so you cannot filter for email-bearing datasets from the catalog — you must
fetch `$limit=1` from each candidate resource and inspect the keys. The per-domain search
(`https://<domain>/api/views.json?search=...`) also returns empty column lists and often
irrelevant top results. Most `data.<state>.gov` domains either don't exist or have no
licensing/STR data; Austin's STR dataset (`2fah-4p7e`) has only property addresses (no owner
contact). Budget time for probing; the two proven datasets above are the reliable ones.

## Target table + insert pattern

Write to `ecosystem_central.lead_scraper.oliabo_leads` (see `references/live-table-schema.md` for
the verified column list + connection strings). **`email` has no unique constraint**, so
`ON CONFLICT DO NOTHING` is a no-op — use a `WHERE NOT EXISTS` dedup guard:

```sql
INSERT INTO lead_scraper.oliabo_leads (full_name, email, source, source_url, notes, created_at)
SELECT 'Full Name', 'email@x.com', 'general-scout:<method>', 'url', 'notes', now()
WHERE NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads WHERE email = 'email@x.com');
```

`city` is nullable — podcast/STR sources can omit it. Set `source` = `general-scout:podcast-rss`
or `general-scout:str-<city>`.

## Pitfalls
- **iTunes Search API rate-limits (403/429).** Firing ~85 terms at `max_workers=12` gets ~half
  the terms 403/429-blocked (persists for minutes, survives a single backoff). Fix: lower
  `max_workers` to ~4 for the iTunes call and wrap it in `fetch_itunes()` — retry 3-4× with
  `time.sleep(2*(i+1))` backoff. RSS *feed* fetches are NOT rate-limited the same way, so keep
  those parallel. Re-running the same script is safe (dedup guard) but returns 0 net-new for
  already-harvested terms — retry only the terms that 403/429'd, or rotate to fresh niches.
- **Slow sequential fetch.** ~1000 podcast feeds with a 15s timeout ≈ 25 min. Parallelize the
  feed fetch and/or drop the timeout to ~8s when speed matters.
- **Buffered background output.** Piping through `tail` hides intermediate progress; the JSONL is
  written only at the end. Don't assume a hang — poll the pid's CPU and `ss` state.
- **Schema drift.** `oliabo_leads` was restructured (email + created_at added, person_uuid FK
  dropped). Verify with `\d lead_scraper.oliabo_leads` before trusting older docs.
- **Two note formats coexist — scope cleanup to YOUR batch.** Newer scripts (0825+) write
  `notes = 'podcast: {collection} | artist: {artist}'` with strict name filters; older scripts
  (0824b/0824e era) write `'Podcast RSS lead: {name} | {host}'` and store RAW `artistName` as
  `full_name` (no `clean_name`/`is_ok_name`). A parallel/older cron still runs the raw-name path,
  so a cleanup querying "today's new rows" ALSO catches that path's rows — and its raw names
  legitimately trip `NON_PERSON`. Before flagging/fixing, separate rows by note-format prefix or
  `created_at` window, or your "inserted N / net-qualified M" accounting will be off and you'll
  end up quietly repairing another scout's rows.
- **Wrap cleanup/fix scripts in `main()` + `if __name__ == '__main__': main()`.** Module-level
  UPDATE code re-runs whenever the module is imported — a verification script that `importlib`s
  the cleanup module to probe its regex will re-execute the UPDATEs. (The 0825 cleanup was
  wrapped; keep doing that on every dated copy.)
- **Count rows changed, not `returncode == 0`.** An idempotent UPDATE guarded by
  `AND status='bad'` returns exit 0 even when 0 rows match. Use `cur.rowcount` or parse the
  `UPDATE n` line from psql stdout, or a re-run misreports "fixed N" with no actual change.
- **Retry 403/429'd terms via import-based TERMS override, not a full re-run.** A tiny retry
  script that `importlib`-loads the dated scrape module, sets `m.TERMS = [failed terms]`, and
  calls `m.main()` re-harvests only the failures (dedup guard makes it safe). Add a ~90s
  `time.sleep` first to cool the iTunes limiter: in 0825c this recovered 3 of 5 persistent-403
  terms; the last 2 stayed 403 after 3 attempts — accept and move on.
