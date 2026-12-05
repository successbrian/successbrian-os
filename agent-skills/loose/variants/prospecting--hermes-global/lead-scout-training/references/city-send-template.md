# City Daily Send Script Template

Fork `chicago-daily-send.py` for each new city. Key parameters to change:

## Configurable Constants

```python
EVENT_DATE = "2026-06-24"        # Your city's event date
EVENT_NAME = "Oliabo Opportunity Night — Chicago"
EVENT_TIME = "6:30 PM - 8:00 PM"
SPEAKER = "Joe Morton, COO of Oliabo"  # Or "Lidy" for Edina
EMAIL_FROM = ""                   # City-specific Gmail
CITY = "chicago"                  # Used in tracking URL path
REGISTRATION_LINK = "https://..." # Event registration page
```

## Location Target List (for pick_top_leads query)

Each city needs its own ARRAY of target cities for the ILIKE filter. Use the major metro area + surrounding suburbs that are within reasonable driving distance of the event.

**Example (Chicago):**
```sql
AND (l.location_city ILIKE ANY(ARRAY['chicago%','evanston%','oak park%','naperville%',
     'aurora%','joliet%','arlington heights%','schaumburg%','skokie%',
     'elmhurst%','lombard%','wheaton%','downers grove%']))
```

## Score Function Location Weights

```python
chicago_area = ['chicago', 'evanston', 'oak park', 'naperville', ...]
if any(ca in city_lower for ca in chicago_area):
    score += 40
elif state_lower in ('il', 'illinois'):
    score += 20
```

## Status Name

Each city uses its own invite status to prevent cross-city collisions:

| City | Status Name |
|------|-------------|
| Edina | `june11_invited`, `june24_invited` |
| Chicago | `chicago_invited` |
| Nashville | `nashville_invited` |
| Atlanta | `atlanta_invited` |

## Tracking URL

```python
mmdd = EVENT_DATE.replace('-', '')[2:6]
tracker_url = f"http://successbrianvps.com:7777/{CITY}?open={mmdd}{email_id}"
```

## Gmail Credentials

Store in the Hermes profile's `.env`:
```
OLIABO_CITY_GMAIL=oliabo.city@gmail.com
OLIABO_CITY_GMAIL_PASSWORD=app-password-here
```
