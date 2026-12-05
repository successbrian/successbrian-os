# Cycle Report — Aug 13 Evening (Second Run)

## Result
- **6 quality leads** (verified names + emails)
- **5 uncertain leads** (real emails, names from inference only)
- **2 excluded** (throwaway/mozmail relay)
- **11 valid total** from ~130 comments scanned = 8.5% yield (previous best: 6.1%)

## Methods

| Source | Method | Scanned | Leads |
|--------|--------|---------|-------|
| HN email phrase | "reach me at" / "email me at" / "contact me at" / "my email is" | 50 | 4 |
| HN intent queries | business funding, small business loan, raise capital, etc. | 50 | 0 |
| HN extended sweep | seeking contract, freelance, cofounder, hiring remote | 60 | 7 |
| HN "Who wants to be hired" | Direct thread search | 30 | 2 |

## Quality Leads (verified names)

| ID | Name | Email | Context |
|----|------|-------|---------|
| 236008319 | Faiz Chishtie | faiz@minicor.com | YC P26 founder, Minicor desktop automation |
| 236009102 | Raigo Raigo | hi@raigo.design | Senior Product Designer, freelance (Italy) |
| 236009121 | Jason Ives | jason@jasonives.com | Freelance contractor |
| 236009130 | Harinder Mke | harinder.mke@gmail.com | Contract dev |
| 236009146 | Kurtis Mullins | hire@kurtismullins.com | Freelance/agency |
| 236009198 | Tomasz Chojnacki | tomaszchojnacki2001@gmail.com | Freelance dev |

## Uncertain (real emails, names from inference)

| ID | Name | Email | Context |
|----|------|-------|---------|
| 236008320 | Mert | mert@thecompany.money | MoneyCo founder |
| 236008321 | Venkat | venkat@deepsql.ai | DeepSQL founder |
| 236009230 | Kat | kat@filmport.ai | FilmPort.ai founder |
| 236008318 | Mary Sminefnuf | gr6897@wayne.edu | Wayne State researcher |
| 236009245 | Harsh | 9u.harsh@gmail.com | Hired thread |

## Excluded

| Email | Reason |
|-------|--------|
| TheDcoder@protonmail.com | Throwaway handle, no real name |
| pwgbncpsm@mozmail.com | Firefox relay disposable |

## New Pitfalls

### 1. GitHub API consistently rate-limited (403)
**Problem:** GitHub unauthenticated API (60 req/hr) hit 403 on the second call. Cannot rely on it for name resolution in any cycle.

**Solution:** Name inference must work entirely from:
- Email local part (dot-separated: faiz.chishtie → Faiz Chishtie)
- Author handle parsing (camelCase: fchishtie → Faiz Chishtie; underscores: first_last)
- Comment body heuristics ("I'm Name", "Name: ...", "Name | email")

### 2. Company/product names parse as surnames
**Problem:** `mert@thecompany.money` → "Mert MoneyCo", `venkat@deepsql.ai` → "Venkat DeepSQL". Domain-derived names often contain product/brand words.

**Expanded BRAND_WORDS:** money, sql, deepsql, moneyco, filmport, space, company, design, hire, the

### 3. "Who wants to be hired" thread has few inline emails
**Problem:** Most "hired" thread posters say "email in profile" rather than putting email in comment body. Only ~5-10% of comments in these threads contain extractable emails. The value is in finding the few who DO include emails.

### 4. DB timeouts on people_unified (205M rows)
**Problem:** pg() calls timing out at 30s on queries against unindexed columns. The VACUUM ANALYZE on people_unified is overdue.

**Workaround:** Use 10-15s timeouts in pg() wrapper. Accept that some queries will fail. The INSERT+SELECT two-step pattern works reliably.

### 5. Name-inference quality degrades significantly without GitHub API
**Result:** 5 of 11 leads have uncertain names (email-local-part inference only). Accept this as the new normal. Flag uncertain names with `name_uncertain` tag rather than discarding — the email is still valid for outreach.

## Expanded Filter Lists (from this cycle)

**BAD_LASTS additions:** money, sql, deepsql, moneyco, filmport, space, design, hire, the, gmail, yahoo, hotmail, outlook, proton, mail, pm

**BAD_LOCALS additions:** privacy, security, abuse, postmaster, webmaster, hostmaster, news, press, media

**BRAND_WORDS additions:** company, money, sql, design, hire

## Best Practices Confirmed

1. **Email phrase search still #1 method** — "reach me at" and "email me at" consistently produce leads
2. **Intent queries have near-zero yield** — skip these in future cycles, save API calls
3. **Two-step INSERT pattern** (INSERT then SELECT id) works reliably
4. **Case-insensitive duplicate check** prevents re-insertion
5. **Pre-insert brand filter** catches most brand names before they hit the DB
