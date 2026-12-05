# Sep 11, 2026 — Blog Scout Session

## Sources checked
- **Reddit API**: 403 blocked (network security). Confirmed still BLOCKED.
- **X/Twitter**: HTTP 200 but returns CSS/JS shell only — no extractable content. Confirmed INEFFECTIVE.
- **WordPress.org forums**: HTTP 200 but renders CSS-only HTML. `output_format=md` link exists in `<head>` but the search URL pattern (`wordpress.org/search/<query>/?in=support_forums&output_format=md`) does NOT render markdown — returns same CSS-only page. Only works on specific topic pages, not search results. Do NOT rely on WP for prospecting.
- **Mastodon API v2**: PRIMARY WORKING SOURCE.

## New working Mastodon instances (Sep 11)
- `infosec.exchange` — HIGH YIELD, returned 15 candidates in one run
- `mastodon.scot` — returned 2 candidates
- `mastodon.xyz` — responds to API
- `mastodon.cloud` — responds to API
- `fosstodon.org` — responds (already known)
- **DEAD instances (DNS failure)**: `techhub.community`, `writing.horse`, `blogg.fediverse.social`, `sfwnightmare.com` — do NOT retry

## New intent-targeted queries (Sep 11)
These queries on infosec.exchange/mastodon.scot yielded fresh prospects:
- `blog writer contact`, `blogger writer`, `blog author email`, `writer contact`, `blog email`, `newsletter writer`, `blog reader newsletter`

## Quality filtering lessons
- **Reject descriptor last names**: "The Fox", "The GothPunk Anthropologist", "Indie RPG Newsletter", "Anti-Fascist Newsletter", "Ticker Berlin" — these are brands/projects, not people
- **Fix compound names**: "Anas Abdulhak makes comics" → first=Anas, last=Abdulhak (strip trailing descriptors)
- **Fix org names**: "Sounds Vegan" → Anne Reis (extract real name from bio)
- **Custom domains okay**: `hey.com`, `protonmail.com`, `regionfree.net`, `soundsvegan.com` all valid personal emails
- **Always verify email not already in DB**: 12,138+ existing blog-scout emails; dedup is critical

## GitHub intent run (Sep 11)
- `blog_scout_intent_run.py` completed: 1 net-new (Ofek Ashery, ofek.ashery@gmail.com, id=290551307)
- Clone timeout on `junghan0611/garden2wikidocs` — expected, skip and continue
- GitHub API rate limit hit on `topic:personal-blog` and `content monetization` queries (403)

## Results
- 11 net-new prospects inserted (IDs 290551307, 290551352–290551361)
- All verified: both `people.people` and `people.emails` rows exist with source='blog-scout'

---

## Sep 11, 2026 — Altair Cron Session (Mastodon Multi-Instance + HN)

### Approach
- **Primary**: Mastodon API v2 across 6 working instances with 15 intent queries
- **Supplementary**: HN blog scout (`blog_scout_hn.py` + quick version)
- **Background execution** for long-running scripts

### Instances tested and results
- `infosec.exchange` — HIGH YIELD (40 accounts per query)
- `mastodon.scot` — WORKING (40 accounts)
- `mastodon.social` — WORKING (40 accounts)
- `tech.lgbt` — WORKING (40 accounts)
- `fosstodon.org` — WORKING (40 accounts)
- `scholar.social` — WORKING (40 accounts)
- `mastodon.xyz` — responds but 0 results for blog queries
- `mastodon.cloud` — responds but 0 results for blog queries
- DEAD: `techhub.community`, `writing.horse`, `blogg.fediverse.social`, `sfwnightmare.com` — DNS failure

### Quality crisis: 16 inserted, ~9 good
The Mastodon multi-instance run inserted 16 prospects but quality was poor:
- Only ~9 had valid personal email domains (gmail.com, yahoo.com, hotmail.com, outlook.com, protonmail.com, icloud.com, me.com)
- Many were organizations/shows/events that passed existing filters:

**Bad entries (organizational/fake):**
- "Demo Ticker Berlin" | demo-ticker-berlin@systemli.org
- "Business Channel" | newsmast@newmast.social
- "Pleiades Gazetteer" | pleiades.admin@nyu.edu
- "Freelance Journalists" | freelancejournalists@iww.org
- "Miami Anti-Fascist" | miaantifanews@riseup.net
- "Sanremo 2026" | spettacoli@diggita.com
- "DJM (freelance for hire)" | cybeardjm@masto.ai
- "Sync For Lemmy" | ljdawson@lemmy.ml
- "WIST Quotations Has Moved!" | wistquotes@friendica.world
- "Pardon My Take" | barstoolsports@sportsbots.xyz
- "LANA ATO" | collab@lanaato.com
- "β Seth Keysor" | theathletickc@sportsbots.xyz

**Good entries (personal email + real name):**
- Grant Marek | grant.marek@sfgate.com (journalist, valid)
- Shane Young | shaneyoungnba@gmail.com
- Kunal Chowdhury | webmaster@kunal-chowdhury.com
- Lindsay Gibbs | lindsay@powerplays.news
- Ofek Ashery | ofek.ashery@gmail.com
- Hao-Ting Tung | haotingtong30@gmail.com
- Tom Swinkels | tomo_swinkels@hotmail.com
- Kevin Quaedvlieg | k.quaedvlieg@outlook.com
- Bruno Mendes | bd_mendes@outlook.com
- Root Metehan | root.metehan@gmail.com
- Metehan Özdeniz | metehanozdeniz@gmail.com
- Efi Salerno | f.efi.salerno@gmail.com
- Anas Abdulhak | abdulhakanas@gmail.com
- Tilly Bridges | tillysbridges@gmail.com
- Sagi Kedmi | sagi@hey.com
- Gabbo Fox | gabbothefox@gmail.com
- Maria Varmazis | varmazis@protonmail.com
- Michael Ledger-Lomas | mledgerlomas@gmail.com
- Anne Reis | anne.reis@soundsvegan.com

### Key lessons
1. **Mastodon search queries too broad**: "blog writer contact" returns random accounts, not bloggers asking about starting/growing/monetizing blogs. Need more targeted queries.
2. **Custom email domains are risky**: sfgate.com, nyu.edu, iww.org, masto.ai, diggita.com, riseup.net, systemli.org, friendica.world, sportsbots.xyz, mastodon.world, lemmy.ml, powerplays.news, kunal-chowdhury.com — most are NOT personal. Require personal domains ONLY.
3. **Name validation needs expansion**: Add organizational indicators to DESC_WORDS: channel, gazette, pleiades, anti-fascist, miami, sanremo, wist, pardon, seth, keysor, athletic, ticker, demo, berlin, freelance, journalists, sync, lemmy, lana, ato, riseup, iww, powerplays, newmast, diggita, sfgate, barstoolsports, sportsbots, masto, kunal, chowdhury.
4. **HN blog scout found 0 new prospects**: All HN commenter emails were either already in DB or didn't pass validation filters. HN remains supplementary but low yield.
5. **GitHub intent-run too slow**: `blog_scout_intent_run.py` exceeded 600s foreground timeout. Background execution works but needs monitoring.

### Validated approach for future runs
- Use Mastodon API v2 with targeted intent queries (not broad "blog writer contact")
- Require personal email domains ONLY (gmail, yahoo, hotmail, outlook, protonmail, icloud, me.com)
- Apply expanded DESC_WORDS filter before insertion
- Verify each entry has both a person name AND personal email domain
- Run HN scout as supplementary only
