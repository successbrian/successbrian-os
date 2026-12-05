---
name: general-scout-podcast-rss
category: prospecting
description: Podcast RSS lead gen with business-name guard.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# General Scout: Podcast RSS Lead Generation

## Method
Uses iTunes Search API (`https://itunes.apple.com/search?entity=podcast&limit=25`) to discover podcasts by niche term, fetches each podcast's RSS feed URL, and extracts the owner's real personal email from `<itunes:owner>/<itunes:email>`, `<managingEditor>`, and `<webMaster>` tags.

## Proven 90-100% Real-Email Rate
This method yields genuine personal emails (gmail.com, yahoo.com, outlook.com, etc.) because:
- RSS feeds often contain `<itunes:owner><itunes:email>` with the host's personal contact
- Personal-domain filter rejects corporate/role-based addresses
- No bot walls (unlike SearXNG web search)

## Key Files
- **Script**: `/home/successbrian/scripts/general_scout_podcast_scrape_0821.py`
- **Migration**: `/home/successbrian/scripts/harden_oliabo_leads_guard.sql`
- **DB Table**: `ecosystem_central.lead_scraper.oliabo_leads`
- **Source tag**: `general-scout:podcast-rss`

## Hardened Business-Name Poison Guard (2026-08-30)
The guard rejects non-person names in TWO layers:

### Script-level (`_is_business_name()`)
```python
BUSINESS_NAME_RE = re.compile(
    r'\b(?:LLC|INC|CORP(?:ORATION)?|LTD|LLP|COMPANY|P\.?C\.?|PLLC|'
    r'PARTNERSHIP|GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|'
    r'SERVICES|CONSULTING|CONSTRUCTION|PROPERTIES|REALTY|'
    r'MANAGEMENT|AGENCY|VENTURES|CHURCH|MINISTRY|'
    r'EDUCATION|FOUNDATION|UNIVERSITY|COLLEGE|SCHOOL|INSTITUTE|SEMINARY|STOREFRONTS?)\b|&',
    re.IGNORECASE,
)
```

### DB Trigger (`lead_scraper.guard_oliabo_leads_insert`)
Same keyword pattern enforced at INSERT time for `source LIKE 'general-scout%'`.

**Keywords added beyond original legal suffixes:**
- `CHURCH|MINISTRY|EDUCATION|FOUNDATION|UNIVERSITY|COLLEGE|SCHOOL|INSTITUTE|SEMINARY|STOREFRONTS?`
- `CLINIC|ACADEMY|CENTER|CENTRE|SPA|SALON|STUDIO|BARBERSHOP|SURGERY|ENTERTAINMENT|FITNESS|COSMETIC|COACHING|WORKER|UNFILTERED|BAR`
  (note: use `BARBERSHOP`, not `BARBER` — bare `BARBER` is a real surname and would false-positive on people named Barber)

These catch organization names (churches, educational institutions, etc.) that don't contain legal suffixes like LLC/INC.

### Positive person-name gate (deployed 2026-09-10)
The script now requires a positive person-name match in addition to the business-keyword
guard. A candidate must have 2-6 tokens, no digits/handles/delimiters, no organization or
show-title hint words, and no non-Latin-only name. This catches names such as
`Mongabay.com`, `Fly Fish Food`, `Woods Hole Oceanographic Institution`, `Geekscape`, and
`Olive` that the keyword-only guard missed.

### Role-email prefix guard (`_valid_email()`, strengthened 2026-09-10)
The role check uses `ROLE_LOCAL_RE`, not only an exact first-segment comparison. It rejects
role aliases with numeric, plus, dot, hyphen, or underscore suffixes, including
`marketing2@`, `info+campaign@`, `marketing-team@`, and `submissions+rss@`. The script enforces the positive person-name gate; the DB trigger enforces the keyword
guard and both dedup rules. Verify the fresh batch after every run.

### Verified leaks that slipped the guard (2026-08-31 batch N — beauty/wellness)
Business/show names that passed and had to be manually deleted (now caught by new keywords):
- `Imperative Entertainment` (→ ENTERTAINMENT), `Face It Botox Bar` (→ BAR),
  `Kropotkin's Barbershop` (→ BARBER), `Graper Harper Cosmetic Surgery` (→ SURGERY),
  `Caffeine and Kilos | Fitness and Coaching Culture w/ Danny Lehr` (→ FITNESS, and the `|`/`w/` is a brand marker),
  `America's Social Worker Unfiltered` (→ WORKER/UNFILTERED), `Tarah and Ellen` (two first names).
Role emails that slipped: `production@artmedia.org.nz`, `vendors@pediatricdt.com`, `Marketing2@faceitbotoxbar.com`.
Rule of thumb: after each run, `SELECT full_name,email FROM ... WHERE source='general-scout:podcast-rss' AND created_at>=now()-interval '10 minutes'`
and eyeball for business names / role emails; delete non-compliant rows via `postgres` superuser
(`successbrian` has INSERT/SELECT/UPDATE but NOT DELETE on `lead_scraper.oliabo_leads`; table owner is `memory_writer`).

### Dedup Guards (both script + DB)
1. **Unique (full_name, email)** — skip exact duplicates
2. **Cross-join guard** — reject email already mapped to DIFFERENT full_name

## Workflow
1. **Rotate TERMS** in script to diversify lead sources (trades, health, finance, legal, local services)
2. **Run script** — processes ~20 terms × 25 results each = ~400 podcasts
3. **Verify results** — confirm 0 org-name leaks, all emails on personal domains
4. **Report** — count of qualified leads inserted

## Results (2026-08-30 session)
- **Podcasts checked**: 419 (15 fresh terms + 5 additional)
- **Feeds with email found**: 55
- **Unique personal emails**: 43
- **Business-name rows rejected**: 9 (strengthened guard working)
- **New qualified leads INSERTED**: 9
- **All emails**: gmail.com or yahoo.com (personal domains)
- **Zero org-name leaks**: ✓

## Next Improvements
- Add positive person-name validation (first+last name pattern) alongside keyword guard
- Monitor email local-part patterns for show/handle emails (e.g., `thebusinesspodcasteditor@gmail.com`)
- Consider adding "STUDIO|PODCAST|SHOW|BROADCAST" keywords if more org names slip through