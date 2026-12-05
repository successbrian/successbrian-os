# Cycle #538 — Expanded Personal-Domain Whitelist (legacy ISP/webmail gap)

## Deployment (2026-08-24)

10 deployed (#5207-#5216), total 3,632, 182 straight cycles.
- **CO DORA (4):** Paul Miller, Madison Morris, Julie Walsh, Matthew Townsend.
- **CA DRE (4):** Guillermina Garcia, Michele Jackson, Paul Lee, Billy Johnson — these were the #533 HELD RESERVES that a prior cycle failed to surface.
- **FL/DBPR (2):** Pamela Hoffman, Elia Perez.

## THE KEY DISCOVERY — the personal-domain whitelist was INCOMPLETE

The `people.people` realtor rosters (co_dora_roster / ca_dre_roster / fl_dbpr) are populated with LICENSED-AGENT registrations that overwhelmingly use LEGACY personal ISP/webmail domains from the late-90s/early-2000s. The skill's original whitelist was only:

```
gmail|yahoo|hotmail|outlook|aol|icloud|live|msn|comcast|att|sbcglobal|verizon|cox|earthlink|ymail|rocketmail|prodigy
```

This MISSED the #533 held CA reserves (Guillermina Garcia @latinmail.com, Michele Jackson @latinmail.com, Paul Lee @hawaii.rr.com, Billy Johnson @cs.com) because their domains are not in the whitelist. Consequence: the fresh-candidate script silently returned 0 name-matched candidates for the legacy-domain pool, and the "~8 FL / ~25 CA remain" estimates were UNDER-counts of the true fresh pool.

## Full domain landscape (DISTINCT domain query, 3 realtor tracks)

Top personal domains by count (all legit personal ISP/webmail, NOT business):
yahoo.com (273), gmail.com (168), aol.com (144), hotmail.com (130), msn.com (62), comcast.net (35), earthlink.net (21), att.net (19), cs.com (16), sbcglobal.net (13), attbi.com (12), netscape.net (12), bellsouth.net (11), juno.com (9), excite.com (9), worldnet.att.net (8), wmconnect.com (7), cox.net (6), mailcity.com (6), latinmail.com (6), live.com (6), netzero.net (6), peoplepc.com (6), lycos.com (6), aim.com (5), frontiernet.net (5), gci.net (5), mindspring.com (5), collegeclub.com (5), outlook.com (5), altavista.com (4), hawaii.rr.com (4), tampabay.rr.com (4), iwon.com (4), home.com (4), go.com (4), uswest.net (4), prodigy.net (4), epix.net (4), rocketmail.com (4), geocities.com (4), mediaone.net (4), bigfoot.com (4), concentric.net (4), address.com (4), angelfire.com (4), charter.net (4), cfl.rr.com (3), ole.com (3), mail.com (3), sprintpcs.com (3), localnet.com (3), gte.net (3), optonline.net (3), ptd.net (3), email.com (3), erols.com (3), nc.rr.com (3), adelphia.com (3), pacbell.net (3), plus `*.rr.com` regional variants (nycap.rr.com, carolina.rr.com, columbus.rr.com, bak.rr.com, tampa.rr.com, hawaii.rr.com, cfl.rr.com, nc.rr.com ...).

## The corrected filter — pull `primary_email ~ '@'` and filter domain in Python

Do NOT over-constrain the SQL. Pull all `@`-bearing rows for the track (a few hundred per track — fast), then in Python:
1. `is_personal_domain(domain)`: accept if `domain.endswith('.rr.com')`, or the first label is in an EXPANDED webmail/ISP set (`cs, netscape, attbi, bellsouth, juno, excite, mailcity, latinmail, netzero, peoplepc, lycos, aim, mindspring, altavista, iwon, home, go, uswest, epix, geocities, mediaone, bigfoot, concentric, address, angelfire, charter, sprintpcs, localnet, gte, optonline, ptd, erols, adelphia, pacbell, wmconnect, collegeclub, frontiernet, gci, ole, gmail, yahoo, ymail, hotmail, outlook, live, msn, aol, icloud, rocketmail, comcast, att, sbcglobal, verizon, cox, earthlink, prodigy`), or the domain == `worldnet.att.net`. Reject `.br` / `.com.br` and other non-US TLDs (sergioefigueiredo@yahoo.com.br is a Brazil email, skip).
2. Apply the name-match local-part gate (unchanged): last-name in local AND (full-first-name OR first-initial+last); reject leading-token != first name (spouse); reject corrupted domains (gmail.comu, yahoo.comm).

This expanded whitelist roughly DOUBLED the fresh pool: CO 12 -> 28, CA 8 -> 29, FL 5 -> 9.

## Data-quality flags still to reject manually

- Wrong-state cities on rosters: co_dora_roster has Memphis/Telluride-ok-but-Saint Louis/Raleigh; ca_dre_roster has Las Vegas NV / Buckeye AZ / Wayzata MN / West Vancouver BC / Mooresville NC; fl_dbpr has Minneapolis MN.
- Spouse/couple local-parts even with full-first match: `alexmonicovergara` (Monica), `seantawnibrown` (Tawni), `ranweivincent` (Ran), `xyangjess` (Jess), `eallenparker` (Parker).
- Name-field corruption where first==last: `ALFRED ALFRED` -> recover "Alfred Cortez" from `alfredcortez@gmail.com`; `Read READ` -> recover "Ernie Read" from `ernieread@gmail.com`; `Barry BARRY` -> `jbarry@uswest.net` first name unknown (skip). Name-enrichment-from-local-part is endorsed (cycle-491 technique), but only when the recovered name is unambiguous.
