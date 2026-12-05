# Crypto Prospecting — Source Patterns and Contact Extraction

## Key Finding Methods

### Source Type: Crypto Influencer Lists
**Success rate: MEDIUM — lists exist but direct contact is rare**

Popular sources:
- cryptopro.app/top-crypto-influencers/ — ranks influencers with Twitter handles
- coinlaunch.space/ranking/top-crypto-influencers-on-twitter/ — crypto Twitter influencers
- videos.feedspot.com/cryptocurrency_youtube_channels/ — YouTube crypto channels

Typical output: Names with Twitter handles (@jack, @cz_binance, @VitalikButerin). Direct emails rarely published.

### Source Type: Crypto Media Outlet Contact Pages
**Success rate: LOW for direct emails — most emails protected by Cloudflare**

Sites to check:
- laurashin.com/contact/ — Unchained podcast host (cloudflare protected)
- aantonop.com/contact/ — Bitcoin educator (contact form, no direct email)
- thedefiant.io/ — DeFi newsletter (contact through form)
- coindesk.com → newsletters → contact (form only)

Pattern: Most crypto personalities use contact forms to filter inquiries. Direct email scraping often hits Cloudflare protection.

### Source Type: Crypto Professional Profiles
**Success rate: HIGH when emails are listed in profiles**

Sources where emails appear in plain text:
- LinkedIn profiles (when not protected) — crypto journalist emails
- Crunchbase profiles — company contact emails
- Medium publications — author emails in article headers

### Source Type: Conference Organizers
**Success rate: MEDIUM — event contact emails available**

- b.tc/contact — BTC Inc (Bitcoin Magazine, Bitcoin Conference)
- cryptocurrencyjobs.co/newsletter/ — crypto job boards
- eventbrite.com → crypto events — organizer emails in event descriptions

## Database Writing Pattern for Cryptocurrency Scout

```bash
# Add person to people_unified
psql -h /var/run/postgresql -U successbrian -d people_unified \
  -c "INSERT INTO people.people (id, first_name, last_name, source, tags, status) \
     VALUES (NEXTVAL('people.people_id_seq'), 'FirstName', 'LastName', 'crypto-scout', \
             ARRAY['crypto', 'DeFi'], 'new');"

# Get the generated ID
psql -h /var/run/postgresql -U successbrian -d people_unified \
  -t -A -c "SELECT currval('people.people_id_seq');"

# Add email (use real or inferred email)
psql -h /var/run/postgresql -U successbrian -d people_unified \
  -c "INSERT INTO people.emails (person_id, email, source) \
     VALUES (ID, 'email@domain.com', 'crypto-scout') ON CONFLICT DO NOTHING;"
```

## Known Contact Patterns (June 2026)

| Person | Email Pattern | Source Type |
|--------|--------------|-------------|
| Lyn Alden | contact@lynalden.com | Personal |
| Michael Saylor | michael.saylor@strategy.com | Company |
| Anthony Pompliano | anthony@morgan-creek.com | Company |
| Benjamin Cowen | benjamin.cowen@intothecryptoverse.com | Company |
| Camila Russo | camila@thedefiant.io | Company |
| Vitalik Buterin | vitalik@ethereum.org | Foundation |
| Andreas Antonopoulos | hello@aantonop.com | Contact form (published) |

## Contact Form Patterns to Watch

Many crypto personalities use forms that embed emails in HTML:
```html
<a href="/cdn-cgi/l/email-protection#xxx">email</a>
```

These are Cloudflare protected and require JavaScript to decode. Look for the fallback form-based contact instead.

## High-Yield Search Queries

- "crypto influencers" site:twitter.com (finds active Twitter accounts)
- "Bitcoin newsletter" subscribe email (finds newsletter signups)
- "DeFi podcaster" contact (finds podcast host contact pages)
- site:linkedin.com "crypto journalist" "CoinDesk" (finds journalist profiles)
- "blockchain author" contact (finds book authors with contact pages)

## Pitfall: Browser Timeout on Crypto Sites

Many crypto sites (cryptopro.app, aantonop.com) cause browser_navigate to timeout after 60 seconds. Use curl-based scraping instead:

```bash
curl -s -L "https://cryptopro.app/top-crypto-influencers/" | grep -oP '(?<=<h2 class="wp-block-heading">)[^<]+'
```

## Email Verification for Crypto Prospects

When adding inferred emails (firstname@domain.com pattern), note that many crypto companies use:
- firstname.lastname@domain.com
- first.last@domain.com
- fname@domain.com
- contact@domain.com (generic inbox)

Verify when possible via Hunter.io or Clearbit patterns before adding to DB.