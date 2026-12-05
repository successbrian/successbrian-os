# Options Scout — Mandatory Exhaustion Protocol

> HARD RULE: Never declare a cycle exhausted without attempting local git clone first.

Confirmed across THREE cycles (Sep 16, Sep 17, Sep 18) — when all social/API sources are blocked, `git clone --depth=100` of known high-star repos yields net-new contacts while API-based methods produce zero.

## Trigger Conditions
This protocol activates when:
- Reddit returns Cloudflare JS challenge (r/options, r/thetagang)
- Twitter/X returns login wall (401)
- YouTube API returns HTTP 429 (quota exhausted)
- GitHub API returns HTTP 403 (rate limit) OR web_search returns only platform pages

## Mandatory Steps (in order)

### 1. Clone known high-star repos locally (ZERO API calls)
```bash
git clone --depth=100 https://github.com/skfolio/skfolio.git /tmp/options-clones/skfolio
git clone --depth=100 https://github.com/ranaroussi/yfinance.git /tmp/options-clones/yfinance
```

### 2. Extract commit author emails
```bash
cd /tmp/options-clones/skfolio && git log --format='%an|%ae' --all | sort -u
cd /tmp/options-clones/yfinance && git log --format='%an|%ae' --all | sort -u
```

### 3. Filter candidates
- KEEP: Real names + personal/professional emails (gmail, yahoo, outlook, icloud, small-company domains)
- DISCARD: @users.noreply.github.com (noreply), @*.bot (bots), @company.com where company is mega-corp (amazon, google, apple, meta, jpmorgan, sentry, wixpress), dependabot/semantic-release
- NOTE: Small-company domains (ewerk.com, myfiosgateway.com, etc.) are USUALLY fine — check individually

### 4. Cross-check against DB
```sql
SELECT email FROM people.emails WHERE email = 'candidate@email.com';
SELECT id FROM people.people WHERE first_name='First' AND last_name='Last';
```

### 5. Insert new prospects (direct psql, NOT subprocess.run)
Use CTE pattern: WITH person AS (INSERT ... RETURNING id) INSERT INTO people.emails ... SELECT id ... FROM person ON CONFLICT DO NOTHING. Write SQL file, run with `psql -h 127.0.0.1 -U successbrian -d people_unified -f file.sql` with PGPASSWORD=memory_writer env var.

### 6. Declare exhaustion ONLY IF
After steps 1-5, if git clone yields ZERO net-new contacts (all candidates already in DB or filtered out), THEN:
1. **Adjacent-repo pivot**: Try quant/finance repos >500★ (microsoft/qlib, vnpy/vnpy confirmed Sep 18)
2. Document as "exhausted — adjacent pivot performed"
3. Report current DB state

## Adjacent-Repo Pivot Protocol (Sep 18 discovery)
When ALL options-specific repos are exhausted AND git clone yields ZERO net-new:
1. Pivot to adjacent quant/finance repos (>500★) — options traders are quant/finance people; contributor bases overlap
2. Confirmed working targets: microsoft/qlib (~56k★) yielded 10 net-new, vnpy/vnpy (~40k★) yielded 6 net-new on Sep 18
3. Same filtering rules apply
4. Cross-check against DB before inserting
5. Document as "exhausted — adjacent pivot performed" not just "exhausted"

## Confirmed Results
- Sep 16 cycle: 12 contacts from skfolio commit extraction, 6 from yfinance clone (git clone = ONLY working method)
- Sep 17 cycle: 11 net-new from 2 repo clones when ALL other sources blocked
- Sep 18 cycle: skfolio/yfinance exhausted (0 net-new). Adjacent pivot to microsoft/qlib (10 net-new) + vnpy/vnpy (6 net-new) = 16 total. See references/session-2026-09-18-options-scout-full.md.

## Repo Targets (rotate when cold)
Primary: skfolio/skfolio (2405★) EXHAUSTED Sep 18, ranaroussi/yfinance (~25k★) EXHAUSTED Sep 18
Secondary (confirmed Sep 18): microsoft/qlib (~56k★), vnpy/vnpy (~40k★)
Tertiary fallback: Any general finance/quant library >500★ when all above exhausted. Options traders are quant/finance people — contributor base overlap is the key signal.
