# Forex Analyst Discovery — Proven Approach (Aug 2026)

## When to Use

When GitHub commit harvesting fails for forex leads (rate-limited, or repos are all spam EA bots), and SearXNG web search returns only broker/commercial sites. This is the **only method that produced real leads** in the Aug 2026 forex scout session — **including GitHub commit email harvesting, which produced 8 of 10 prospects** when the right search keywords are used.

## Why SearXNG Fails for Forex (GitHub DOES Work)

- **SearXNG forex queries** return only broker/advertiser domains (forex.com, forexfactory.com, fxstreet.com, myfxbook.com, xe.com, investing.com) regardless of query specificity. Searching for `"forex trader" email gmail contact` returns the same 8-10 broker sites as `forex trading strategies 2026`.
- **GitHub forex repos** are 80%+ MQL4/MQL5 Expert Advisor spam, signal-selling storefronts, and license-system pages. **However** — the remaining ~20% that are genuine developer projects (pinescript libraries, MT5/MT4 bots, quant finance tools, trading signal bots) contain **real commit authors with verified, non-GitHub-noreply emails**. This is the highest-yield forex prospect source available. See Source 5 below.

## What Works: Direct Analyst Discovery

Navigate directly to forex news site author pages. These analysts publish daily, have verified bios, and are real people — even though emails are not publicly listed.

### Source 1: investinglive.com (formerly ForexLive)

**Author page pattern:** `https://investinglive.com/author/<slug>/`

**Yield (Aug 2026):** 4 analysts found, all new to DB:

| Name | Slug | Role | Articles |
|------|------|------|----------|
| Giuseppe Dellamotta | giuseppe-dellamotta | Forex/Macro Analyst | 4,340 |
| Justin Low | justin-low | Editor/Analyst | — |
| Eamonn Sheridan | eamonn-sheridan | Analyst | — |
| Greg Michalowski | greg-michalowski | Technical Analyst | — |

### Source 2: IG.com (DailyFX)

**URL:** `https://www.ig.com/uk/news-and-trade-ideas` (DailyFX now redirects here)

**Yield (Aug 2026):** 5 analysts found, all new to DB:

| Name | Role |
|------|------|
| Chris Beauchamp | Chief Market Analyst |
| Aaron Bright | Analyst |
| Axel Rudolph | Senior Technical Analyst (FSTA) |
| Tony Sycamore | Market Analyst |
| Fabien Yip | Analyst |

### Source 3: FXStreet (PROVEN — Aug 6, 2026)

**Author page pattern:** `https://www.fxstreet.com/author/<slug>/`
**Discovery page:** `https://www.fxstreet.com/analysis/latest` (lists 10+ analysts per page with bylines)

**Method:** Browser-navigate to `/analysis/latest`, scroll for author bylines, then navigate to each author page to verify bio and role. Author pages render cleanly with name, bio, and social links — no Cloudflare, no login wall.

**Yield (Aug 6, 2026):** 8 analysts found, all new to DB:

| Name | Slug | Role |
|------|------|------|
| Barbara Rockefeller | barbara-rockefeller | President, Rockefeller Treasury Services; ex-Citibank FX trader |
| Chuck Butler | chuck-butler | The Aden Forecast; markets since 1973 |
| Nick Mastrandrea | nick-mastrandrea | Market Structure Trader |
| Slobodan Drvenica | slobodan-drvenica | Windsor Brokers contributor |
| Sachin Kotecha | sachin-kotecha | Multi-Asset Trader; Professor, International Trading Institute |
| Matthew Ryan | matthew-ryan | CFA; Ebury senior market analyst |
| Alexander Kuptsikevich | alexander-kuptsikevich | FxPro senior market analyst |
| Peter Iosif | peter-iosif | ACA, MBA |

**Note:** Like all analyst pages, no personal emails are exposed. Enrichment pipeline handles discovery. Curl returns only generic `contact@fxstreet.com` — browser navigation is required for author discovery.

**Additional finds (Aug 6, 2026 — second session):** 3 more analysts discovered on FXStreet /analysis/latest:

| Name | Slug | Role |
|------|------|------|
| Ghiles Guezout | ghiles-guezout | Market Analyst, FXStreet (stocks, trading, crypto) |
| Christina Parthenidou | christina-parthenidou | Market Analyst, Trading Point/XM (MSc Economics, Erasmus) |
| Gregor Horvat | gregor-horvat | Chief Technical Strategist, Wavetraders (forex since 2003, Slovenia) |

The /analysis/latest page continues to surface new analysts with each cycle. Existing analysts (Rockefeller, Butler, Mastrandrea, Drvenica, Kotecha) still appear but are already in DB.

### Source 4: YouTube Channel About Pages (LOW but non-zero yield)

**Yield (Aug 6, 2026):** 2 leads from 23 channel checks (~9%):

| Name | Channel | Email |
|------|---------|-------|
| Iliya Sivkov | @TradingFanatic | iliya.tradingfanatic@gmail.com |
| Boris Schlossberg | @BKForex (co-host w/ Kathy Lien) | contact@bktraders.com |

Most forex YouTube channels do NOT expose emails — but mid-tier channels (10K–500K subs) occasionally list business emails in their About section. Worth checking as a secondary source after FXStreet analyst discovery.

**Yield (Aug 26, 2026 session):** Confirmed ~9% from 6 channel checks:

| Channel | Email | Notes |
|---------|-------|-------|
| @TradingFanatic | iliya.tradingfanatic@gmail.com | Iliya Sivkov, 212K subscribers, real personal email |
| @BKForex | contact@bktraders.com | Boris Schlossberg, co-host with Kathy Lien, business email |
| @TheTradingChannel | support@thetradingchannel.net | Support email (not personal), lower quality |
| @RaynerTeo | — | Uses contact form only, no email exposed |
| @HumbledTrader | — | Uses contact form only, no email exposed |
| @TheChartGuys | — | No email in About section |

**Method:** `curl -s -A "Mozilla/5.0..." "https://www.youtube.com/@<handle>/about" | grep -oiE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'`

### Source 5: GitHub Commit Email Harvesting — PROVEN (Aug 26, 2026)

**GitHub commit harvesting produced 8 of 10 successful prospects** in the Aug 26, 2026 session — the highest-yield forex prospect source. The key is searching for the RIGHT keywords — not `"forex"` broadly (which returns spam bots), but specific developer niches that attract real individual contributors.

**Search patterns that work (via GitHub Search API):**
```bash
# Pine Script developers (TradingView forex indicator creators)
api.github.com/search/repositories?q=pinescript+forex&sort=updated&per_page=5

# MT5/MT4 trading bot developers
api.github.com/search/repositories?q=mt4+expert+advisor&sort=updated&per_page=5

# Algorithmic/quant forex trading
api.github.com/search/repositories?q=quant+forex&sort=updated&per_page=5
api.github.com/search/repositories?q=forex+trading+language:python&sort=updated&per_page=5

# Trading bots / robots
api.github.com/search/repositories?q=trading+bot+python&sort=updated&per_page=5
api.github.com/search/repositories?q=trading+robot&sort=updated&per_page=5
```

**Extraction pipeline:**
1. Search repos via GitHub API → get `full_name` (owner/repo)
2. Fetch commits: `GET /repos/{owner}/{repo}/commits?per_page=10`
3. For each commit, extract `commit.author.email` and `commit.author.name`
4. Filter out `noreply@github.com`, `actions@github.com`, and bot emails
5. Cross-reference GitHub user profile API (`GET /users/{username}`) for real name + bio + blog
6. If profile API fails (org or not found), infer real name from email pattern

**Prospects found via this method (Aug 26, 2026):**
| Repo | Contributor Name | Email | Tags |
|------|-----------------|-------|------|
| BrockStar3540/mr-scrooge-v6 | Carl Brock | brockstarmediacorp@gmail.com | forex, trading-bot |
| NadirAliOfficial/-MT5-LSTM-Trading-Bot-GBPUSD- | Nadir Ali Khan | nadiralikhanofficial1@gmail.com | forex, ai |
| realityscripts-create/REALITY-FOREX-TRADING- | Leeroy Chirwa | realityfx20@gmail.com | forex, education |
| Tebuswereke-Deogratious/WebProject | Deogratius Tebuswereke | tebuswerekedeogratious@gmail.com | forex, education |
| BaShah-s/Bashah-Traders | Nawab Ahtisham | nawabahtisham310@gmail.com | forex, education |
| jayadevrana/pinescript-fvg-* | Jayadev Rana | bluealgocapital@gmail.com | forex, pinescript |
| ohayotaro/claude-finance | Ryotaro Ohashi | ohashi.ryotaro@gmail.com | forex, quant |
| JordanB1201/trading-robot | Jordan Bennett | jordanbennett012@gmail.com | forex, trading-bot |

**Repos to skip (confirmed low-value Aug 26):**
- `EarnForex/PositionSizer` — uses `contact@earnforex.com` (generic business email, org account)
- `Aingtea75/AurumPulse_XAUUSD` — commit name "Aingtea75", email `tea33276@gmail.com` (username-based, XAUUSD not forex pairs)
- MQL4/MQL5 codebase repos — commit author names are generic ("MetaEditor" or bot names)

**Name extraction note:** GitHub commit author names are sometimes handles ("T-Deogratius", "Bashah", "ohayotaro"). Cross-reference with the GitHub user profile API for the real name and blog. If the profile API fails, infer from the email pattern (e.g., `nawabahtisham310@g...` → "Nawab Ahtisham", `ohashi.ryotaro@g...` → "Ryotaro Ohashi").

## DB Insertion Pattern

**Recommended: batch SQL with `psql -f` (single session, correct `currval()` behavior):**

```bash
# Write all INSERTs to a single .sql file, then execute once
cat > /tmp/forex_scout_batch.sql << 'SQLEOF'
INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email)
VALUES ('Carl', 'Brock', 'forex-scout', ARRAY['forex','trading-bot'], 'new', 'brockstarmediacorp@gmail.com');
INSERT INTO people.emails (person_id, email, source)
VALUES (currval('people.people_id_seq'), 'brockstarmediacorp@gmail.com', 'forex-scout')
ON CONFLICT DO NOTHING;
SQLEOF
psql -h /var/run/postgresql -U successbrian -d people_unified -f /tmp/forex_scout_batch.sql
```

**Avoid:** The two-step `INSERT` + `SELECT id ... LIMIT 1` pattern shown in older templates. `SELECT-before-INSERT` on the 200M+ row `people.people` table can timeout, and `ORDER BY id DESC LIMIT 1` can match the wrong person when duplicate names exist under different sources. Use `currval('people.people_id_seq')` within the same `psql -f` session — it returns the ID from the immediately preceding `nextval`.

## Pitfalls

- **Name-level dedup gaps** — `people.people` has a unique constraint ONLY on `id`, not on `(first_name, last_name)`. `ON CONFLICT DO NOTHING` on `INSERT INTO people.people` without specifying a conflict target only triggers on `id` (auto-generated via `nextval`, so it always succeeds). **Duplicate person rows will be created** if the same name exists under a different source. Always check for existing entries by name AND primary_email before inserting. (Aug 2026: Carl Brock had a pre-existing entry under a different source without `primary_email` set — the INSERT created a second row.)
- **Cloudflare on Forex Factory** — `https://www.forexfactory.com/forum` triggers Cloudflare bot detection. Don't waste browser cycles here.

## Email Issue (Partially Resolved — see Source 5)

The FXStreet/investinglive.com/IG.com analyst sources listed above do NOT expose personal emails. However, **GitHub commit email harvesting (Source 5) bypasses this entirely** — developer commits contain real email addresses. For the analyst-only sources (Sources 1-4), use the enrichment pipeline (MSV) for email discovery.

## Pitfalls — Continued
- **investinglive.com/author/ returns 404** — The ForexLive author directory page (`https://investinglive.com/author/`) is gone as of Aug 2026. Individual author pages (`/author/<slug>/`) may still work but must be navigated directly — no directory browsing.
- **IG.com news listing hides analyst bylines** — `https://www.ig.com/uk/news-and-trade-ideas` and tag pages show article titles and "IG Spread betting and CFD Trading" brand attribution but no individual analyst names in the listing view. Individual article pages must be opened to find author names.
- **YouTube About pages — low but non-zero** — Forex YouTubers rarely expose business emails in their About sections, but mid-tier channels (10K–500K subs) occasionally list them. Batch curl 10-20 channels per cycle; expect ~5-10% yield. The 1M+ subscriber channels remain managed by agencies with no creator emails.
- **Nitter for X/Twitter** — `nitter.net` returns no emails for forex analyst handles. Auth-walled behind X login.
- **ForexCrunch, EarnForex, ForexBoat** — curl returns either no emails or generic webmaster/admin addresses, no individual contacts.
