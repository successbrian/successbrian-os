# Aug 7, 2026 — Second Cron Session

**12 leads, 302 profile checks, 4.0% yield**

## Key Innovation: name_from_email_v3()

The original `name_from_email()` had three critical bugs that were silently dropping legitimate leads:

### Bug 1: Only first domain part
`domain_root = domain.split('.')[0]` only took ONE part. For `jacques.chester.id.au`, it took `jacques` — losing "chester" entirely. **Fix:** strip TLDs from ALL domain parts, then use all remaining parts as name candidates. `jacques.chester.id.au` → clean_parts = `['jacques','chester']` → "Jacques Chester".

### Bug 2: CamelCase fails on lowercase
`re.findall(r'[A-Z][a-z]+|[a-z]+', 'chrissterling')` returns `['chrissterling']` — one word. **Fix:** common first-name prefix matching. Scan `COMMON_FIRST` set for prefixes, split at boundary. `chrissterling` → "Chris" + "Sterling".

### Bug 3: TLDs in local parts
`abhilash.kantamneni.us@member.mensa.org` — the `.us` in the local part looks like a name boundary but is a TLD. **Fix:** filter TLDs from local-part splits too, and prioritize domain extraction when local part looks TLD-contaminated.

## Leads Found

| # | Name | Email | Method |
|---|------|-------|--------|
| 1 | Chris Sterling | chris@chrissterling.me | Domain prefix split |
| 2 | George McBay | george@mcbay.net | Username+domain combo |
| 3 | Jacques Chester | hn@jacques.chester.id.au | Multi-part domain |
| 4 | Abhilash Kantamneni | abhilash.kantamneni.us@member.mensa.org | Manual fix (TLD trap) |
| 5 | Bryan Larsen | bryan@larsen.st | Local-part + domain fix |
| 6 | Yurii Rashkovskii | yrashk@inferal.com | GitHub |
| 7 | Paul Houle | paul.houle@ontology2.com | Local-part dots |
| 8 | Matthew Gaiser | 13mdg5@queensu.ca | GitHub |
| 9 | Steven Shack | steven@stevenshack.com | Domain prefix split |
| 10 | Chris Stockbridge | chris@stockbridges.org | Domain prefix split |
| 11 | Alex Israelov | israelov@mentraglass.com | Manual fix |
| 12 | Adam Smith | adam@adam.net | Existing #231694638, email added |

## Rejections

- **Mighty Media** (bigiain@mightymedia.com.au) — brand-name full-name detection
- **Westwind Innovations** (westwind.innovations@gmail.com) — brand-name full-name detection
- **Mastodon Online** (jamesshore@mastodon.online) — mastodon.online trap
- **dang** (hn@ycombinator.com) — YC employee, business email
- **nooneelse** (zcfuyx4rq5@snkmail.com) — snkmail.com disposable

## New Pitfalls Discovered

1. **Local-part TLD confusion:** When the email local part contains segments that are also TLDs (`.us`, `.me`, `.io`), the parser splits on dots and gets garbage. Always filter TLDs from local-part splits.
2. **Brand-name full-name detection:** Domain extraction can produce "Mighty Media" or "Westwind Innovations" as a "full name". Check the FINAL extracted name against BRAND_WORDS, not just intermediate domain parts.
3. **`firstname@mcdomain` pattern:** When HN username is `firstnamelastname` (georgemcbay) but domain is just the surname (mcbay.net), combine email local part as first name + domain root as last name.
4. **snkmail.com is disposable:** Added to the skip list alongside passinbox.com, mailinator.com, mailer.me.

## Queries Used (27 total, 9 terms × 3 tags)

Round 1: business line of credit, startup business loan, equipment financing business, business working capital, business credit building, new business owner funding, entrepreneur loan, get a business loan, corporate credit card startup, business expansion funding, business credit for startups, small business grants

Round 2: how to get business loan, business financing options, small business capital, startup funding need, seeking investor business, business credit score tips, new llc need credit, raise capital small business, sole proprietor llc, business bank account, merchant cash advance, invoice factoring business, minority business funding, veteran business loan, equipment financing small business
