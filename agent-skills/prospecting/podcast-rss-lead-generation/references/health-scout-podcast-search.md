# Health-Topic Podcast RSS Hunting (Aug 26, 2026 session)

## When to use
When the **health-scout** cron prompt asks to find prospects (names + emails) discussing
blood sugar, inflammation, GLP-1, Ozempic, and related topics from Reddit, Twitter, and
health forums — and those sources are blocked or email-less (see health-scout-github
SKILL.md for the platform-access reality).

Reddit's old.reddit.com JSON endpoints return "Not Found"; oauth.reddit.com returns
403/parse errors. Twitter/X does not surface personal emails in bio search snippets.
Health forums (patient.info, inspire.com, medhelp.org, dailystrength) return
"Human Verification" pages or require login via curl. **Podcast RSS `<itunes:owner>`
tags are the only reliable source** for real names + real emails of people publicly
discussing health topics.

## Working search terms (proven Aug 26, 2026)

iTunes Search API keywords that surface health-coach/nutritionist/practitioner podcasts:

```
glp-1          ozempic        blood sugar       semaglutide
tirzepatide    mounjaro       wegovy            inflammation weight loss
diabetes podcast  glp1 weight loss  ozempic journey
blood glucose diet   anti-inflammatory   functional medicine diabetes
intermittent fasting blood sugar
```

## Proven health-topic feeds (extracted from RSS, with owner emails)

| Podcast | Host Name | Email | Domain |
|---|---|---|---|
| The Dose of It | Taylor Mae | taylormaemcdd@gmail.com | gmail.com |
| The GLP1 Girl Code Podcast | Nyk Bokuniewicz | nykirl@substack.com | substack.com |
| GLP-1 Tribe | Eric Eden | hello@glp1tribe.com | glp1tribe.com |
| On The Pen GLP-1 News | Dave Knapp | dave@onthepen.com | onthepen.com |
| Midlife Body Reset | Tiffany-Marie Lindsey | midlifebodyrest@gmail.com | gmail.com |
| GLP-1 Digest Podcast | Ashwin Sharma | ashwin.sharma1793@gmail.com | gmail.com |
| Ozempic and Me | Ashley ODriscoll | corcoranashley86@icloud.com | icloud.com |
| Investigating Ozempic | Bernadette Fisers | investigatingozempic@gmail.com | gmail.com |
| Hack Your Blood Sugar | Karen Kennedy | karen@realfood-matters.net | realfood-matters.net |
| Health Beyond Weight Loss | TaShawn Davis, RN | tashawndavisrn@gmail.com | gmail.com |
| Sick of Pricks | Mary | sickofprickspodcast@gmail.com | gmail.com |
| You Got This! Type 2 | Paul Garay | yougotthispodcast@icloud.com | icloud.com |
| Solving Type 2 Diabetes | Tom Kreider | tom@solvingtype2diabetes.com | solvingtype2diabetes.com |

## DB insertion edge case (name collisions)

When following the two-step insert pattern from the health-scout cron prompt:
```sql
INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('Fn','Ln','health-scout',ARRAY[...],'new');
SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' LIMIT 1;
```
If a pre-existing record with the same first_name + last_name exists (e.g. from
`thatsthem_relative` or `msv_relative` sources), the `LIMIT 1` SELECT may return
the OLD ID, attaching the email to the wrong (older) person record. The newly
inserted health-scout record becomes orphaned with no email.

### Verification step after batch insert
```sql
-- Check for orphaned health-scout records (no email)
SELECT id, first_name, last_name FROM people.people
WHERE source='health-scout'
  AND NOT EXISTS (SELECT 1 FROM people.emails WHERE person_id=id);

-- Clean up: delete orphaned health-scout records
DELETE FROM people.people WHERE id=<orphaned_id>
  AND NOT EXISTS (SELECT 1 FROM people.emails WHERE person_id=id)
  AND source='health-scout';
```

## Email filter refinements for health topics
Health coaches and practitioners often use business emails (hello@, contact@) on
their own domain — these ARE personal contact emails, not role-based service emails.
Only filter out podcast-hosting platform domains:
```
@anchor.fm, @simplecast.com, @transistor.fm, @buzzsprout.com, @libsyn.com,
@podbean.com, @spreaker.com, @megaphone.fm
```
Do NOT filter `hello@own-domain.com` — that is the host's business contact.
