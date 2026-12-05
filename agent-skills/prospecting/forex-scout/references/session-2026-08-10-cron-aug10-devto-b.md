# Forex Scout — Aug 10, 2026 Cron Session B

## Summary
5 new prospects from dev.to (browser-based). GitHub skipped per saturation. 6 query variants + #forex tag page scanned. ~60 profiles evaluated.

## New Prospects (DB IDs)

| # | Name | Email | ID | Source Chain |
|---|------|-------|-----|-------------|
| 1 | Lawrence Liu | smartlitchi@gmail.com | 235259302 | dev.to #forex tag → GitHub xqliu → clone nofx |
| 2 | Andrii Zakharkin | andreynd@gmail.com | 235260146 | dev.to xauusd search → GitHub Jungle-Sven → LinkedIn → clone std_dev_ohlcv |
| 3 | Abdelrahman Al allaqi | a.alallaqi@gmail.com | 235260343 | dev.to xauusd search → GitHub alallaqi → clone go-calma-redact ("Your Name" git config) |
| 4 | Masih Maafi | masihmoafi12@gmail.com | 235260830 | dev.to eurusd search → GitHub masihmoafi → clone Elpis |
| 5 | Alper San | alper@alpersan.dev (+ alpersan@hotmail.com.tr) | 235261426 | dev.to eurusd search → GitHub aprsn (NOT alpersan!) → clone finage-example-widget |

## Query Variants Used
1. `forex+trading+bot` — all known profiles
2. `forex+mt5+python` — vital7777/java2890 (known), swapanroy (known)
3. `forex+mql5+ea+trading` — all known
4. `forex+trading+algorithmic+quant` — surfaced andyb1979 (company), nashetking (known), isabellerad (dry), qcautomation (dry)
5. `xauusd+trading` — **productive**: alallaqi, jungle_sven. Also kalos889 (dry)
6. `eurusd+forex+trading` — **productive**: masihmoafi, alpersan
7. `#forex` tag page — surfaced xqliu (Lawrence Liu), vathsaman (dry), andr_diasmoreiraprol_b (dry)

## New Dry Holes
| Handle | Reason |
|--------|--------|
| kalos889 | API company content marketer, "kalos" handle-only, 23 posts, no links |
| luedev | "LueDev" handle, no real name, 3 thin posts |
| alphasignals | Brand account, not a person |
| skyriss | "SKYRISS BACKLINKS" brand |
| snapnews | News aggregator brand |
| tradebysajjad | Handle-only, no links |
| abrownfox001 | Handle-only, 446 Polymarket spam posts |
| vathsaman | Aman Vaths = Founder/CTO of Nadcab Labs (company, not personal) |
| andr_diasmoreiraprol_b | André Dias Moreira Prol — 150 AI-generated posts, SEO spammer, bilingual dupes |
| qcautomation | "Ray" single name, 63 AI-generated posts, "404 bio not found" |
| isabellerad | "Isabelle" single name, no links, listicle content |
| whalessecret | Company ("Whale's Secret" / ScriptApiLib) |
| andyb1979 | Andrew Burnett-Thompson, CEO of SciChart (company) |
| tomhardy | Generic name, likely brand account |
| san_siwu_* | Hex suffix, content farm |
| shivam_sharma_* | Hex suffix, content farm |

## New Patterns Discovered

### GitHub username mismatch
dev.to profile's GitHub link may point to a DIFFERENT username than the dev.to handle. **alpersan** on dev.to → **aprsn** on GitHub. Always click through from dev.to to confirm the actual GitHub username before attempting `git clone`.

### LinkedIn on GitHub → real name
When GitHub profile uses a handle name (e.g., "Jungle-Sven") but has a LinkedIn URL, the LinkedIn URL often contains the real name (e.g., `linkedin.com/in/andrii-zakharkin/`). Check the LinkedIn link on the GitHub profile sidebar BEFORE cloning — extract real name from the URL.

### "Your Name" git config with valid email
alallaqi's commits showed "Your Name <a.alallaqi@gmail.com>". The email was valid even though git user.name was unconfigured. When you see "Your Name" as git author, check if the email domain/local-part looks like a real person's email before skipping.

### Trading-specific repo not on GitHub
alallaqi's gold trading bot post wasn't backed by a GitHub repo, but his OTHER repos (go-calma-redact, SurfSense) had his email. When the trading repo isn't found, clone ANY repo the author has.

## GitHub Throttle Notes
Hit the anti-abuse throttle 3x this session. 8-10 second cooldowns between clones cleared it. Pattern: after ~5 successful clones, throttle kicks in. The `aprsn` clone succeeded after a 10-second wait following the previous clone failure.
