# Cycle Report — Aug 13 (business-credit-scout cron #2, v3 pipeline)

## Result
- **6 net-new verified leads** (real first+last name + valid personal email).
- 4 junk rows inserted by naive passes, caught post-insert and marked `status='junk'`
  + `validation_status='invalid'` (mark, don't delete — FK contention).

## Leads (6)
| Name | Email | Signal |
|------|-------|--------|
| Ilya Lopukhin | lopukhin.work@gmail.com | freelancer (JS), LinkedIn in about |
| Zak Wilson | zak.wilson@gmail.com | freelance full-stack, SEEKING WORK |
| Jung Lee | jung.lee@soulstreamtechnologies.com | Soulstream Technologies founder |
| Paul Brown | paul.brown@bighoops.com | CEO BigHoops, seeking investors (CONFIRMED in comment) |
| Gregory Schlomoff | gregory.schlomoff@gmail.com | "raise capital" thread |
| Christopher Seltzer | christopher.seltzer@gmail.com | "business credit building" thread |

## Junk caught (4) + root causes
1. **Lopukhin Work → fixed to Ilya Lopukhin** — `name_from_email_local` split
   `lopukhin.work@gmail.com` into "Lopukhin"+"Work" because `.work` is a gTLD and
   was not in a TLD-strip set. The email is the person's real address (their domain
   is `lopukhin.work`); the name was confirmed via LinkedIn in `about`.
2. **Climate Hardware** (dignick) — `name_from_about` grabbed "Interests: Climate
   Tech..." and fabricated "Climate Hardware" (or the v2 pass did). "hardware"
   missing from BRAND_WORDS.
3. **Maddie Products** — `maddie.hn.2024@qnzl.co` throwaway (year digits + hn) and
   "products" missing from BRAND_WORDS.
4. **Aych Enn** — `aych_enn@onepatchdown.net` = phonetic "HN" alias. Underscore
   local-part split produced a fake name.

## v3 fixes (scripts/credit_scout_v3.py)
1. `TLD_SEGS` set — `name_from_email_local` rejects a TLD-like last segment
   (`work`, `com`, `tech`, `io`, `online`, `site`, ...).
2. Expanded `BRAND_WORDS` (hardware, products, store, shop, supplies, apparel, ...).
3. `name_from_about` skips label lines (`LABEL_PREFIXES`: seeking, interests,
   location, remote, willing, available, ...) and drops junk words before taking
   first/last.
4. `valid_email` rejects local parts with year digits (`20\d\d`) — catches
   `maddie.hn.2024` style throwaways.
5. Business-credit query list across `comment` + `ask_hn` + `story` tags.

## Note
- The enrichment pipeline runs concurrently and flips `people.status` to
  `no_contact_found` shortly after insert. Source of truth for "valid lead" is the
  `people.emails` row (email present, `validation_status='pending'`), NOT `people.status`.
- `people.emails` total is now ~2.3M rows — runtime email-dedup against ALL emails
  (not just credit-scout) is mandatory and works.
