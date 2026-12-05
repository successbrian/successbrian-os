# Email Extraction Regex & Post-Insert Verification — Aug 27, 2026

Two classes of bug cost a full verification re-run this cycle. Both are reusable pitfalls.

## 1. Obfuscated-email regex false positives (the big one)

The legacy obfuscation pattern in `email-phrase-search-aug12.md`:

```python
at_pattern = re.compile(r'([A-Za-z0-9._%+-]+)\s*(?:at|@|&#64;|\[at\])\s*([a-zA-Z0-9.-]+)\s*(?:dot|\.|\[dot\])\s*([a-zA-Z]{2,})', re.IGNORECASE)
```

is BROKEN: `\s*` before `at` lets `at` match *inside* ordinary words, so prose like
"documentation series", "applications if", "exploitation not", "globalization it"
produce garbage emails: `document@ion.series`, `applic@ions.if`, `exploit@ion.not`,
`globaliz@ion.it`. These were ~60% of a naive run's output.

### Fixed pattern (use this instead)

```python
EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
# explicit delimiters only — never a bare "at"/"dot" glued to a word
OBF_RE = re.compile(
    r'(?<![A-Za-z0-9])([A-Za-z0-9._%+-]+)\s*(?:\[at\]|\(at\)|&#64;)\s*([A-Za-z0-9.-]+)\s*(?:\[dot\]|\(dot\))\s*([A-Za-z]{2,})(?![A-Za-z0-9])',
    re.IGNORECASE)
# spaced form REQUIRES whitespace: "name at domain dot com"
OBF_SPACED_RE = re.compile(
    r'\b([A-Za-z0-9._%+-]+)\s+at\s+([A-Za-z0-9.-]+)\s+dot\s+([A-Za-z]{2,})\b',
    re.IGNORECASE)
```

Additional `good_email()` guards that cut noise:
- `lp.startswith('+') or lp.startswith('-')` (drops `+hn2602@regard.com` job-board tags)
- `len(lp) <= 1 or len(dom.split('.')[0]) <= 1` (drops `d@a.we` prose artifacts)
- TLD not in (js/css/png/jpg/svg/woff/ttf/map/gif)
- lp not in {'username','user','name','email','example','test','you','foo','bar',...}

## 2. psql boolean `=ANY(tags)` cast gotcha (verification)

When verifying a tag via string concatenation:

```sql
SELECT p.first_name || '|' || ('business_credit'=ANY(p.tags)) ...
```

Postgres casts the boolean to TEXT as `true`/`false` (NOT `t`/`f`). So comparing the
captured value against `'t'` in Python falsely reports "tag missing" for every row
even when the tag is present. Use an explicit form instead:

```sql
SELECT ... || CASE WHEN 'business_credit'=ANY(p.tags) THEN '1' ELSE '0' END ...
-- or: || (('business_credit'=ANY(p.tags))::int)::text
```

## 3. Status auto-transitions during verification

The enrichment pipeline (name_resolve/MSV) picks up fresh `status='new'` rows and flips
them to `processing`/`enriched` within seconds of insert. Do NOT treat `status != 'new'`
as a verification failure — accept {new, processing, enriched} and just REPORT the
distribution. The invariants that matter are: email row is unique, person name matches,
`source='credit-scout'`, and the `business_credit` tag survives the transition (it does).

## 4. Name-resolution fallbacks that worked this cycle

- **GitHub direct-username lookup (`GET api.github.com/users/{hn_username}`)** is the
  highest-yield name fallback — many HN authors reuse their handle on GitHub with a real
  `name` field set (e.g. `strzibny`→Josef Strzibny, `gregghy`→Gregorio Silvestri,
  `aboova1`→Andrew Boova, `pors`→Mark Pors). Always try this before giving up on a
  candidate. Caveat: if the GitHub `name` is inconsistent with the handle (e.g. handle
  `robjampar` but name "Robert Parker"), treat it as unverified and DROP — same handle on
  two platforms doesn't guarantee same person.
- GitHub `blog` field domain → full name: user `andrelcanada`, blog `andrelacke.com` ⇒
  Andre Lacke (the "canada" in the username was location, not surname).
- Company site Notion calendar link leaks username: thecompany.money →
  `calendar.notion.so/meet/mertdeveci/tlmc` ⇒ Mert Deveci.
- HN Algolia `tags=story` search on the product name reveals founder first names in the
  launch text ("Hey we're Faiz and Saheed and we built Minicor").

## 5. `hello@` local-part is NOT always generic

Do not blanket-skip `hello@`. Indie founders legitimately publish `hello@theirdomain.com`
(hello@sensonym.com, hello@traceapp.info). Skip `hello@` only for known-corporate domains.
Keep skipping `info@ / support@ / careers@ / jobs@ / team@ / admin@ / sales@ / hr@ / press@ / noreply@`.

## 6. Broader phrase set (post-saturation)

With 7.9k+ credit-scout rows, the classic 4 phrases are mostly exhausted — ~6 of 9
"new" leads this cycle were already in DB. Adding intent phrases surfaced net-new founders:
`"shoot me an email"`, `"drop me an email"`, `"ping me at"`, `"happy to chat"`,
`"i built"`, `"im building"`, `"my startup"`, `"solo dev"`. Dedup by email BEFORE
inserting (`SELECT person_id FROM people.emails WHERE email=...`) — and also check
person+source, so a repeat author gets email-linked rather than duplicated.
