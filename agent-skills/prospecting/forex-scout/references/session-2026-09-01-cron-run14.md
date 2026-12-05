# Sep 1 Run 14: AUG-2021 + JUL-2021 — xau false-positive cluster

**Result: 27 net-new clean prospects** (64 raw → 37 junk cleaned).

AUG-2021 + JUL-2021 windows mined via 13 targeted terms (after dropping `xau`).
144 repos processed (sorted by stars desc).

## Root cause of contamination (58% junk rate)

The bare `xau` search term matched **X11 `libXau`/`xauth`** library repos and
**`xaut`** (Tether Gold token / authentication) repos in 2021 windows. These
repos are committed by OSS maintainers (FreeBSD, NetBSD, RedHat, SUSE, Mandriva,
linux-m68k) whose emails are corporate/org, NOT individual forex traders.

Observed false-positive repo cluster:
- `Xaubpo/Xaubpo`, `OksPro/XAutonomos`, `xaureee`, `Xaubetary`, `kangxb-xaut`,
  `BulleXToken/BulleXAudit`, `x-Long/xaut-blockchain-explorer`, `xaunwilson`,
  `massithekings/programming-courses-f2xauh`

This was the Tier 102 warning ("consider dropping `xau` or adding word-boundary")
materializing at scale in 2021 windows.

## Junk cleaned (37 records: 11 tasks, 39 emails, 37 people)

Three categories:
1. **Corporate/OSS emails** (20): @ibm.com, @redhat.com, @suse.com, @intuit.com,
   @arturia.com, @armory.com, @wavebridgelabs.com, @hellocld.com, @marsworks.com,
   @greenfield-br.com, @openet.com, @dotcomintl.com, @mentormate.com,
   @dronecode.org.uk, @netbsd.org, @freebsd.org, @linux-m68k.org, @mandriva.org,
   @reinform.de, @student.codam.nl, @doolittle.boa.org
2. **Handle/title/fragment names** (12): Thomas Iii, Bertil Private,
   Trading Master, Smiltnieks Art, Mujoko Mujoko, Anvar Personal, Dr Bubeck,
   Davidazzi Ibm, Azurekn Ght, Mostafiz Mri, Engelbert Rez, Liang Xaut
3. **Name/email mismatch** (5): Machiel Toorn (mcvdt07@), Kohei Morino
   (april20@), Mohammad Khavari (mvc@), Alex Gendin (ukkeefy@), Jhonatan Maia
   (johnwssh@)

## Script hardening (forex_scout_v4.py)

- **Removed `xau` from SPECIFIC_TERMS** (root fix — eliminates X11/xaut cluster;
  gold coverage preserved via `xauusd`, `gold-ea`, `gold-trading`, `gold-scalper`).
- **REJECT_REGEX += `xauth|libxau|xautolock|xautomation|xaudio|xaut|xaur|xaub|xaup|xauh|xaun`**
  (defense-in-depth for repos surfaced by other terms).
- **JUNK_EMAIL_PATTERNS += 21 corporate/OSS domains** listed above.
- **SKIP_FIRST_NAMES += `trading`,`smiltnieks`,`mujoko`,`anvar`,`dr`,`davidazzi`,`azurekn`,`engelbert`**
- **SKIP_LAST_NAMES += `iii`,`private`,`mri`,`master`,`art`,`personal`,`rez`,`xaut`,`ibm`,`ght`**

All verified via py_compile + re.compile + 8 logic tests (PASS).

## Window status

AUG/JUL-2021 yielded 27 clean net-new (above the <10 exhaustion threshold, but
clearly thinning vs 31 for OCT-2021). **WINDOWS advanced to JUN-2021 + MAY-2021.**

**Note on `xau` term:** it was productive for AUG-2025 windows (Tier 97) but is
a net-negative for 2021 windows. If JUN/MAY-2021 also thins, the 2021 GitHub
supply is approaching exhaustion — surface new sources to Meghan (HN Show HN via
GitHub commits, MQL5.com developer profiles, Mastodon fediverse forex).

## MSV enrichment concurrency note

During cleanup, `people.personal_connections` had 64 rows with
`connected_person_id` in the run's ID range, but ALL were `source='msv_scraper'`
connections created by the enrichment pipeline (linking forex-scout people to
MSV-scraped relatives). These are NOT forex-scout records and were left intact.
Only `source='forex-scout'` rows were cleaned.
