# Health Scout — Aug 31, 2026 Session (hardening)

## Outcome
- 16 clean leads inserted (1946 → 1962 health-scout total).
- First naive run inserted 14 leads of which 12 were garbage; second run 16 of
  which 6 were garbage. Final: 16 verified name↔email pairs.
- Hardened run script: `cron/health_scout_run_fresh.py` (Altair profile cron dir).

## The core failure: partial name↔email match
The original scripts insert the artist name with ANY clean email from the feed.
This produced garbage last names (`Erin Six`, `Robyn Faith`, `Circle Win`,
`Nj Life`, `Grub Ashes`, `Department Hmjnutrition`) because `name_from_artist()`
takes `parts[-1]` (last word) which is often a credential/role/number, while the
email only matched the FIRST name.

**Fix — two gates are mandatory:**

### Gate 1: name↔email cross-match (only insert if a name token is in the email)
```python
def name_email_match(first, last, email):
    local = re.sub(r'[^a-z]', '', email.split('@')[0].lower())
    for tok in (first, last):
        t = re.sub(r'[^a-z]', '', tok.lower())
        if len(t) >= 3 and t in local:
            return True
    return False
```
Require this BEFORE insert. It kills guest/co-host emails (`rachel@...` for
`Katie Roseborough`) and role-name garbage.

### Gate 2: NAME_STOP — non-person words that must never be a name token
`{'support','comment','circle','dev','psc','win','ads','speaker','expert',
'dietitian','nutritionist','mentor','coach','host','six','life','ashes','grub',
'thermography','department','nj','bras','retirable','goodbinder','enrg', ...}`
Reject any first/last name whose normalized form is in NAME_STOP.
Also cap name token length at 15 chars (kills concatenated GitHub logins like
`Mohammedkhalediran`), and reject `^[A-Z]{2,4}$` last names (credential abbrevs).

## Two more critical clean_email bugs

### TLD whitelist — trailing junk in emails
`[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,10}` greedily captures trailing
words as the TLD: `gmail.comFaceboo`, `fastfeastrepeat.comhttps`, `gmail.comVisit`.
**Fix:** extract `domain.rsplit('.',1)[-1]` and require it in a VALID_TLDS set.
Never trust the bare regex.

### Ingest/hosting domains and "+hash" tags
Podcast hosting platforms expose their ingest address, not a personal email:
- `info+616863dfc2b7fd0012aae529@mg-eu.acast.com` (Acast)
- `podcasts33+176bd214@anchor.fm` (Spotify/Anchor)
- `support.carnivorelifestyle@proton.me` (support segment)

**Fix:** block domains {acast.com, anchor.fm, megaphone.fm, libsyn.com,
buzzsprout.com, transistor.fm, simplecast.com, captivate.fm, redcircle.com,
spreaker.com, podbean.com, art19.com, omny.fm, blubrry.com, podtrac.com,
chartable.com, fireside.fm, hypercast.studio, freedompodcasting.com, ...};
reject `+[0-9a-f]{6,}` in local; reject any dot-segment in BLOCK_LOCAL.

## Company-suffix false positives
`Co` / `Pte` as prefix filters reject real surnames: `Cooper`, `Cohen`,
`Peters`, `Peterson`. **Fix:** short suffixes (co, inc, corp, ltd, plc, pte,
gmbh, ...) must be EXACT-match only, never prefix; only longer org words
(Podcast, Network, Coaching, ...) use prefix matching.

## "firstname@domain" leads are GOOD but last name unverifiable
`aidan@idealnutrition.com.au` (Aidan Eerkens), `doron@eatritenutrition.com`
(Doron Vaday), `kindal@fitwomensweekly.net` (Kindal Boyle) are real leads where
the last name comes from artistName and is NOT in the email. Accept them (the
email is clearly the person's) — do not require last name in the email. The
NAME_STOP gate (not a strict both-names-match rule) is the correct tradeoff.

## Clean final leads (16, all name↔email verified)
Eoin Costelloe, Austin Dudzinski, Sheri Bullock (Fast Feast Repeat), Esther
Yunkin, Jake Mey, Matt Raffenberg (GitHub), Kindal Boyle (Fit Women's Weekly),
Sarah Fucinari, Aidan Eerkens (Ideal Nutrition AU), Doron Vaday (EatRite),
Akos Nyerges (Harvard), Adam Stanaland (Duke), Melisha Meredith, Ian Wellman,
Emily Stuart (apetito.co.uk), Declan Henderson (apetito.co.uk).

## Search terms that yielded fresh leads this run (previously unused)
GLP-1 registered dietitian, Ozempic diabetes educator, semaglutide nutrition,
type 2 diabetes nutritionist, insulin resistance fasting, blood glucose
monitoring, inflammation gut health doctor, metabolic health doctor, weight
loss medication doctor, GLP-1 telehealth doctor, diabetes reversal dietitian,
carnivore blood sugar, low glycemic diet, hormone weight loss coach, menopause
weight loss doctor, prediabetes coach, A1C reversal, glucose spike, sugar
addiction, metabolic syndrome doctor, GLP-1 nurse practitioner, semaglutide
obesity doctor, insulin resistance women, metabolic reset, diabetes remission
dietitian.
