# Webinar Scout Session — June 27, 2026

## Search Targets Used
- Reddit r/UpcomingWebinars
- Twitter/X webinar professionals
- Marketing blogs and webinar platforms
- Individual practitioner websites

## Key Finding Pattern

**Individual practitioners > platforms for contact discovery**

Most success came from searching for individual webinar professionals ("webinar coach", "webinar consultant", "webinar presenter") rather than platform-hosted webinar lists. Practitioners often have personal websites with contact pages exposing emails.

**Working search patterns:**
```
"webinar host author presenter"
"webinar marketing expert"
"webinar conference speaker"
"Digital Marketing Webinar Speaker - Marco Bonomo"
"webinar expert" speaking contact
```

## Database-Inserted Prospects (10 total)

| Name | Role | Email | Source URL |
|------|------|-------|------------|
| Daniel Waas | GoToWebinar Webinar Wrangler, Director of Marketing | daniel.waas@appfolio.com | LinkedIn profile, DanielWaas.com |
| Chima Mmeje | Senior Content Marketing Manager, Moz (webinar host) | chima@thefcdc.org | Moz webinars, LinkedIn |
| Marco Bonomo | Digital Marketing Webinar Speaker (SEO) | hello@marcobonomo.co.uk | MarcoBonomo.co.uk |
| Nick Sasaki | Ninja Marketing Coach, webinar training expert | nick@nicksasaki.com | NickSasaki.com |
| Sherry Bonelli | Digital Marketing Speaker & Writer | sherry@earlybirddigitalmarketing.com | EarlyBirdDigitalMarketing.com |
| Anna Osherov | Event Marketing Expert ("Eventologist") | anna@annaosherov.com | AnnaOsherov.com, LinkedIn |
| Jason Fladlien | GOAT Webinars expert ($500M+ sales) | jason@onetomillions.com | OneToMillions.com |
| Omar Zayas | Webinar expert (Done Together Webinar System) | omar@donetogetherwebinars.com | DoneTogetherWebinars.com |
| Nancy Griffin | Webinar speaker, keynote presenter | nancy@contentomarketing.com | ContentoMarketing.com |
| Grant Ainsley | Media trainer, webinar engagement expert | grant@grantainsley.com | GrantAinsley.com |

## SQL Pattern Used

```sql
-- Insert person
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('First','Last','webinar-scout',ARRAY['webinar'],'new');"

-- Get person ID  
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT id FROM people.people WHERE first_name='First' AND last_name='Last' LIMIT 1;"

-- Insert email
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.emails (person_id,email,source) VALUES (ID,'email','webinar-scout') ON CONFLICT DO NOTHING;"
```

**Note:** The `id` column DOES have a working sequence in `people_unified` (unlike ecosystem_central). Direct INSERT without explicit id works and RETURNING id succeeds. This was confirmed working during this session.