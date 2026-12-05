# GitHub Commit Email Harvesting — Lead Discovery Fallback

## When to Use

When SearXNG is down (SEARXNG_URL unset, daemon crashed, network unreachable) and you need to find real people with verified contact info for lead generation.

## Why It Works

Every git commit carries the author's real email address — it's git's identity mechanism, not an opt-in profile field. GitHub's public API lets you:
1. Search for repos about any topic (no auth needed for 60 req/hr)
2. Read commit history (emails are always present)
3. Read user profiles (names, bios, companies, locations)

The key insight: **people who build repos about "business credit" or "small business funding" are either business owners seeking credit or professionalsserving that market** — both are quality leads.

## 3-Stage Pipeline

### Stage 1: Search for Topic-Relevant Repos

```bash
curl -s --max-time 15 \
  "https://api.github.com/search/repositories?q=TOPIC_KEYWORDS&sort=updated&per_page=10" \
  -o repos.json
```

**Keyword strategy:** Use broad OR groups to cast a wide net:
- `"business+credit"+OR+"small+business+funding"+OR+"startup+funding"`
- `"business+loan"+OR+"SBA+loan"+OR+"merchant+cash+advance"`
- `"entrepreneur"+OR+"small+business+owner"+OR+"startup+founder"`

Sort by `updated` to find active repos (not abandoned ones with stale emails).

**Parse the results:**
```python
import json
with open('repos.json') as f:
    data = json.load(f)
for repo in data['items']:
    print(f"{repo['full_name']} | owner: {repo['owner']['login']}")
```

### Stage 2: Fetch Commits

```bash
curl -s --max-time 10 \
  "https://api.github.com/repos/OWNER/REPO/commits?per_page=3" \
  -o commits.json
```

3 commits per repo is usually enough — the first commit typically has the repo owner's real email. More recent repos have more recent emails.

**Batch pattern (serial, avoids rate limits):**
```bash
for repo in "owner1/repo1" "owner2/repo2" "owner3/repo3"; do
  curl -s --max-time 10 \
    "https://api.github.com/repos/$repo/commits?per_page=3" \
    -o "/tmp/gh_c_$(echo $repo | tr '/' '_').json"
done
```

### Stage 3: Extract Emails + Enrich Names

```python
import json, glob

leads = []
for f in glob.glob('/tmp/gh_c_*.json'):
    with open(f) as fh:
        commits = json.load(fh)
    if not commits or isinstance(commits, dict):  # error response
        continue
    for c in commits[:1]:  # first commit is usually the owner
        email = c['commit']['author']['email']
        name = c['commit']['author']['name']
        # Filter out GitHub proxy/bot emails
        if 'noreply.github.com' not in email and 'users.noreply.github.com' not in email:
            leads.append({'name': name, 'email': email, 'repo': f})
```

**Enrich names via user profiles:**
```bash
curl -s --max-time 10 "https://api.github.com/users/USERNAME" -o profile.json
```
Returns `name`, `bio`, `company`, `blog`, `location` — even when `email` is null on the profile (which it usually is).

## DB Insertion Pattern

Use the same `ON CONFLICT DO NOTHING` pattern as the main swarm:

```bash
# Insert person
psql -h /var/run/postgresql -U successbrian -d people_unified -c \
  "INSERT INTO people.people (first_name,last_name,source,tags,status) 
   VALUES ('Fn','Ln','credit-scout',ARRAY['business_credit'],'new');"

# Get the ID (handles both new insert AND existing person)
PID=$(psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \
  "SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' LIMIT 1;")

# Insert email
psql -h /var/run/postgresql -U successbrian -d people_unified -c \
  "INSERT INTO people.emails (person_id,email,source) 
   VALUES ($PID,'email@example.com','credit-scout') ON CONFLICT DO NOTHING;"
```

## Pitfalls

### GitHub noreply emails
`123456+username@users.noreply.github.com` is GitHub's privacy proxy — NOT a real email. Filter these out aggressively. Only keep emails from actual email providers (gmail.com, outlook.com, custom domains, .edu addresses).

### Bot commits
Repos built with `gpt-engineer-app[bot]`, `lovable[bot]`, etc. have bot author emails. Skip repos where ALL commits are from bots — check for at least one human author.

### Local-only git emails
Some developers configure git with `user@Mac-mini.local` or `user@hostname.local` — these are not deliverable. Filter out any email with a `.local` TLD or hostname-only domain (no real TLD). Also watch for `user@ComputerName.local` (macOS default) and `user@MachineName` (no dot at all).

**Filter pattern:**
```python
# Block non-deliverable emails
blocklist = ['noreply.github.com', 'users.noreply.github.com', '.local']
if any(b in email.lower() for b in blocklist):
    continue  # skip
if '.' not in email.split('@')[1]:  # no TLD = local hostname
    continue
```

### Pipe-delimited title suffixes in git author names
Some git author fields include job titles or tool names separated by `|`: `"Emmanuel Okeowo | Software Engineer"`, `"Alice Chen | Data Scientist"`. The `|` separator bleeds into the name field and breaks first/last name parsing.

**Fix:** Always strip everything after `|` before parsing names:
```python
name = commit['commit']['author']['name']
name = name.split('|')[0].strip()  # drop " | Title" suffix
parts = name.split()
```

### Multi-category repo interleaving (Aug 2026)
When fetching commits from multi-category search results, the naive approach iterates repos in search order (all inflammation, then all metabolic, then all CGM...). If you only fetch the first N repos, you get exclusively one category. This wastes API calls on saturated categories.

**Fix:** After deduplicating across all search results, **shuffle by category** before taking the top-N slice:
```python
# BAD — all inflammation repos first, metabolic/CGM never reached
repos_to_fetch = unique_repos[:20]

# GOOD — round-robin by category
from collections import defaultdict
by_cat = defaultdict(list)
for r in unique_repos:
    by_cat[r['category']].append(r)
interleaved = []
for i in range(max(len(v) for v in by_cat.values())):
    for cat in ['inflammation', 'metabolic', 'cgm', 'glp1']:
        if i < len(by_cat[cat]):
            interleaved.append(by_cat[cat][i])
repos_to_fetch = interleaved[:20]  # ~5 per category
```

### Rate limiting
### Rate limiting

Unauthenticated GitHub API: **60 requests/hour**. Authenticated: **5,000/hour**. For scout runs:
- Search: 1 request
- Commits: 1 per repo (10 repos = 10 requests)
- Profiles: 1 per user (10 users = 10 requests)
- Total per run: ~21 requests — well within unauthenticated limit

**PITFALL — multi-search exhaustion (Aug 2026):** Running 4 parallel search queries before fetching commits consumes the rate budget. The forex scout did 4 searches + 36 commit fetches = 40 requests in ~90 seconds. Combined with stale commit files from other concurrent scouts, the 60/hr limit was exhausted and all commit files returned rate-limit errors. **Fix:** Use 1-2 searches max, fetch commits for top 5 repos per search only, and check if the commit file starts with `{` (error JSON, not array) before parsing.
- Search: 1 request
- Commits: 1 per repo (10 repos = 10 requests)
- Profiles: 1 per user (10 users = 10 requests)
- Total per run: ~21 requests — well within unauthenticated limit

### Duplicate detection
The same person may appear as a repo owner AND a contributor on multiple repos. Deduplicate by email before inserting. The `ON CONFLICT DO NOTHING` on `people.emails` handles the DB side, but the person insert will create duplicates if you don't check first.

**Best practice:** build a set of `(first_name, last_name)` pairs and deduplicate before DB insertion.

### Name parsing from git author field
Git author names come as a single string: `"Moiz - Ur - Rehman"`, `"Dr. Ernesto Lee"`, `"Xoyagems"`. For multi-word names:
- `first_name` = first word
- `last_name` = remaining words joined
- Business names (no clear person name) → use as-is with `first_name` = org name, `last_name` = "Business" or "Contact"

## Proven Results (Aug 5, 2026)

SearXNG was down for the business credit scout. GitHub fallback found **9 leads with verified emails** in ~15 minutes:

| Name | Email | Signal |
|------|-------|--------|
| Mukul Nehate | mukulnehate@gmail.com | Startup-Funding-Analysis repo |
| Moises Beltran | moises.beltranx7@gmail.com | blog-smallbizfinance owner |
| Moiz Ur Rehman | moizr1732@gmail.com | AI business funding lead system |
| Farah Cisse | ffcisse@berkeley.edu | SmallBiz_Analytics_Pipeline |
| Kin Lane | kin@apievangelist.com | Fintech API specs (uncapped, fundera, etc.) |
| Xoyagems | remoteincome42@gmail.com | "Alternative lending and Business Credit Leveraging" |
| André Picanço | andreeeepicanco@gmail.com | "Business, Credit, Economics enthusiast" |
| Nelson Fernandez | nelson1869ai@gmail.com | "business-loan" repo |
| ABM Wealth Tea | abmwealthtea@gmail.com | "your-business-funding-advocate" repo |

**Yield:** 9 leads from ~25 repos searched. ~36% hit rate (real email from searched repo). All inserted as IDs 234801654–234801662.

## Extending to Other Lead Types

The pattern generalizes to any lead type — just change the repo search keywords:

| Lead type | Repo search query |
|-----------|------------------|
| Business credit | `"business+credit"+OR+"business+funding"+OR+"small+business+loan"` |
| Real estate investors | `"real+estate+investment"+OR+"property+wholesale"+OR+"fix+and+flip"` |
| Insurance leads | `"insurance+agency"+OR+"insurance+broker"+OR+"life+insurance"` |
| Network marketers | `"mlm"+OR+"network+marketing"+OR+"direct+sales"` |
| Crypto traders | `"crypto+trading"+OR+"defi"+OR+"cryptocurrency+bot"` |
| **Forex traders** | ⚠️ **LOW YIELD** — forex repos are dominated by MQL4/MQL5 Expert Advisor spam and signal-selling storefronts. 29 repos found across 4 searches (Aug 2026), but all commit fetches failed due to rate limit. Even when commits succeed, few forex repo authors use real emails. Prefer the **analyst discovery approach** instead: browser-navigate to investinglive.com/author/<slug> or ig.com/uk/news-and-trade-ideas for real names. See `references/forex-analyst-discovery.md`. |
| **Options trading** | See `references/options-trading-github-prospects.md` — proven 8-lead haul Aug 2026; use `"options+trading+thetagang"`, `"covered+calls+options"`, `"options+wheel+strategy+python+trading"` |
| **Health / GLP-1** | See `references/health-glp1-scout-queries.md` — multi-query approach across 4 sub-categories |

### Health/GLP-1 lead generation (proven Aug 5, 2026)

Run **4 parallel GitHub searches** to cover different health sub-domains, then fetch commits from the union:

1. **Inflammation:** `"inflammation"+OR+"anti-inflammatory"+OR+"chronic+inflammation"+OR+"autoimmune"` — 2,848 repos
2. **Metabolic/weight:** `"weight+loss"+OR+"obesity"+OR+"metabolic+health"+OR+"insulin+resistance"+OR+"type+2+diabetes"` — 12,983 repos
3. **Blood sugar/CGM:** `"blood+sugar"+OR+"glucose+monitoring"+OR+"cgm"+OR+"insulin+pump"` — 8,960 repos
4. **GLP-1/drugs:** `ozempic+semaglutide+wegovy+mounjaro+tirzepatide+in:description,readme` — 52 repos (high precision, low volume)

**Yield (Aug 5):** 26 leads from ~37 repos → 24 with verified emails. ~65% hit rate (real email per searched repo). The GLP-1-specific search returned only 52 repos but 7/8 had real emails — highest signal-to-noise ratio.

**Pitfall — combined OR with quoted phrases:** `"blood+sugar"+OR+"glucose+monitor"+OR+"diabetes+tracker"+OR+"GLP-1"+OR+"ozempic"` returned **0 repos**. GitHub's parser chokes when bare drug names are OR'd with quoted multi-word phrases. Split drug names into a separate search with `in:description,readme` for precision, and keep the CGM/diabetes queries separate.

**Pitfall — repos with only GitHub noreply emails:** Some developers enable GitHub's email privacy setting (`123456+username@users.noreply.github.com`). Their repos show up in search but commit emails are useless. Check for this before assuming a repo failed — the person is real, but you need to find their email elsewhere. 2 of 26 leads (Michel Nivard, Jin-Young An) had only noreply emails.

### Options Trading lead generation (proven Aug 6, 2026)

SearXNG was down for the options trading scout. GitHub fallback found **8 leads with verified emails**:

Run **3 GitHub searches** to cover options/wheel/theta territory:

1. **Options + theta:** `options+trading+thetagang` — 1 repo (TastyMechanics), high precision
2. **Covered calls:** `covered+calls+options` — 156 repos (pick top 5 by recency)
3. **Wheel + Python:** `options+wheel+strategy+python+trading` — 6 repos (high precision, all relevant)

**Yield (Aug 6):** 8 leads from ~20 repos → 10 with commit emails fetched → 8 with verified real emails. **80% email hit rate** (vs 36% for business credit and 65% for health/GLP-1 — options traders build tools with real git configs).

| Name | Email | Signal |
|------|-------|--------|
| Liu Xie | lshane1985@gmail.com | options-monitor: CSP & covered call monitor (v1.10.10, 5 stars) |
| Karthik Brovibes | karthik220290@gmail.com | stonkbro: PMCC, covered calls, puts, 37-lesson TA course |
| Justin Lang | justintimefordinner@gmail.com | Trading Dashboard: CSPs, covered calls, LEAPs, VIX |
| Ethan A | ethan_a@mail.com | optimize: Wheel strategy with IBKR API |
| Stathis Bauwow | sbauwow@gmail.com | schwagent: ⭐19 AI wheel/theta agent, Schwab API, Telegram |
| Chris Marsh | c.e.marsh@gmail.com | agentic-trading-system: Autonomous AI wheel, real CSP filtering |
| Bader Ale | bader53.ale@gmail.com | quant-wheel: Markov/Monte-Carlo/BS + 5-LLM council |
| Vahagn Madatyan | vahagn.madatyan@accenture.com | wheel-it: Algo wheel template, Apache 2.0 |

### Name resolution for handle-only commit authors (Aug 29, 2026 — Users API method)

The `.patch` + `.atom` bypass returns the git commit author name, which is
frequently a single-token handle (e.g. "philipodonnell", "sbauwow") or a
project-as-author artifact (e.g. "Goyal Group"). `normalize_name` rejects
these because they have fewer than 2 words. The **Users API** resolves them:

1. **Parse the Atom feed** (`github.com/OWNER/REPO/commits.atom`) to extract
   the GitHub username from `<entry><author><name>USERNAME</author></name>`
   alongside each commit SHA.

2. **Call `GET /users/{username}`** to fetch the profile `name` field —
   this is the real name the developer entered in their GitHub profile settings.

3. **Verify** the recovered name matches the email local-part prefix
   (e.g. "Gaurav Poddar" + `gauravpoddar80@gmail.com` → "gauravpoddar" matches ✓).

**Example:** Commit author "Goyal Group" on `Gaurav06Poddar/options-pricing-suite`
with email `gauravpoddar80@gmail.com`. Username from Atom: `Gaurav06Poddar`.
`GET /users/Gaurav06Poddar` → `name: "Gaurav Poddar"`. Inserted as Gaurav Poddar.

**API budget:** Users API uses the core 60/hr unauthenticated quota (1 request
per unique username). Allocate ~40 for user lookups per harvest cycle. Only
call when `normalize_name` rejects the name AND the email local-part has no
dots/underscores/camelCase (otherwise `recover_name_from_email` suffices).

**Fallback:** When the profile `name` is null, fall back to email local-part
recovery (see previous pitfall for handle-without-profile-names approach).

See `references/options-trading-github-prospects.md` and
`references/options-scout-cycle-2026-08-29.md` for cross-skill consistency.
This technique was proven in the options-trading-scout v3 harvest (37 API calls,
20 candidates, 8 net-new DB inserts including Users-API-resolved names).

Full details in `references/options-trading-github-prospects.md`.
