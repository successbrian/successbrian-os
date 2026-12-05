# Forex Scout — Search Patterns & Sources

## Key Finding Methods

### Source Type: Trading Platforms (TradingView)
**Success rate: MEDIUM — profiles exist but direct contact is rare**

TradingView profiles often show:
- Chart authors with names in public display
- Company email patterns (firstname@tradingview.com for team members)
- Public figures with known domains (tradingwithrayner.com, candlecharts.com)

### Source Type: Forex Forums
**Success rate: LOW for direct emails — most use platform messaging**

- r/Forex — active trading discussions (access via web search, browser timeouts)
- Forex Factory — forum traders (some profile pages with contact info)
- Myfxbook — community rankings (limited public contact)

### Source Type: YouTube Channels
**Success rate: LOW-MEDIUM — channel owners may have contact pages**

- Individual forex educators with websites
- Signal providers with contact forms
- Trading strategy channels with business inquiries

## Database Writing Pattern for Forex Scout

```bash
# Add person to people_unified (CRITICAL: must use NEXTVAL for id)
psql -h /var/run/postgresql -U successbrian -d people_unified \
  -c "INSERT INTO people.people (id, first_name, last_name, source, tags, status) \
     VALUES (NEXTVAL('people.people_id_seq'), 'FirstName', 'LastName', 'forex-scout', \
             ARRAY['forex','trader'], 'new');"

# Get the generated ID (if using RETURNING)
psql -h /var/run/postgresql -U successbrian -d people_unified \
  -c "SELECT currval('people.people_id_seq');"

# Add email (use real or inferred email)
psql -h /var/run/postgresql -U successbrian -d people_unified \
  -c "INSERT INTO people.emails (person_id, email, source) \
     VALUES (ID, 'email@domain.com', 'forex-scout') ON CONFLICT DO NOTHING;"
```

## Known Contact Patterns (June 2026)

### Trading Platform Emails
Company email patterns observed for TradingView team:
- firstname@tradingview.com (executives)
- firstname.lastname@tradingview.com (decision makers)

### Educator Domains
Public-facing forex educators use their own domains:

| Person | Email Pattern | Source Type |
|--------|--------------|-------------|
| Denis Globa | dgloba@tradingview.com | TradingView CEO |
| Andrew Kirillov | akirillov@tradingview.com | TradingView Co-Founder |
| Nik Vakulich | nvakulich@tradingview.com | TradingView |
| Constantin Ivanov | civanov@tradingview.com | TradingView |
| Enrico Paccusse | epaccusse@tradingview.com | TradingView |
| Rayner Teo | rayner.teo@tradingwithrayner.com | Forex educator |
| Nial Brennan | nial@babypips.com | Trading educator |
| Steve Nison | steve@candlecharts.com | Candlestick expert |
| Carolyn Baker | carolyn@cboto.com | Forex educator |

## Known Forex Personalities (June 2026)

These names are commonly found in forex educational content and TradingView:
- Rayner Teo — popular forex educator (tradingwithrayner.com domain)
- Nial Brennan — babypips.com contributor
- Steve Nison — candlestick charting expert (candlecharts.com)
- Carolyn Baker — cboto.com forex educator

## TradingView Executive Contacts

Public-facing TradingView team members with forex/trading focus:
- Denis Globa — CEO (tradingview.com)
- Andrew Kirillov — Co-Founder/CFO
- Nik Vakulich, Constantin Ivanov, Enrico Paccusse — TradingView decision makers

## Quality Signals

**High-intent forex prospects:**
- Active TradingView chart authors (regular posting schedule)
- Forex youtube channel owners with contact forms
- Forum moderators who answer trading questions
- Trading educators with course offerings