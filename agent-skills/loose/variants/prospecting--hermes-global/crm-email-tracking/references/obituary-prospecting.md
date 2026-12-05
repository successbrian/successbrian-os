# Obituary Prospecting — Survivor & Commenter Name Extraction

## Why Obituaries

Obituaries list **living people** — surviving spouses, children, siblings, grandchildren, and commenters. Every survivor name is a warm lead connected to the deceased's community. Commenters are usually friends, neighbors, or colleagues who cared enough to write — they're active community members.

## What to Extract

| Source | Data | Quality |
|--------|------|---------|
| "Survived by" section | Spouse name, children, grandchildren, siblings, their spouses | High — these are close family, often local |
| "Preceded in death by" | Names of deceased relatives | Low — these are dead |
| Commenters | People who wrote condolence messages | Medium — friends/neighbors, often mention their city |
| Obituary author/contributor | Sometimes listed | Medium |

## Source: Funeral Home Websites

Morris Nilsen Funeral Chapel (serves Edina/Richfield/Bloomington — within 50mi):
`https://www.morrisnilsen.com/obituary/`

Other Twin Cities funeral homes to check:
- washburn-mcreavy.com
- gillbrothers.com
- huberfuneral.com (Excelsior/Mound)
- gearty-delmore.com (Plymouth)
- bradshawfuneral.com (Stillwater)

## Extraction Pattern

```python
import re, urllib.request

def scrape_obit(url, default_city="Edina"):
    """Extract survivor names from an obituary page."""
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=10) as r:
        html = r.read().decode('utf-8', errors='ignore')
    
    # Strip scripts and styles
    html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
    html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL)
    text = re.sub(r'<[^>]+>', '\n', html)
    
    names_found = []
    for line in text.split('\n'):
        s = line.strip()
        if any(x in s.lower() for x in ['survived', 'survivors', 'surviving', 'preceded']):
            names = set(re.findall(r'\b([A-Z][a-z]+ [A-Z][a-z]+)\b', s))
            for n in names:
                # Filter out obituary boilerplate
                junk = ['survived','surviving','preceded','funeral','service','donation',
                        'flower','order','condol','guest','family','children','grandchildren',
                        'parents','siblings','brother','sister','mother','father','daughter',
                        'son','wife','husband','memory','chapel','obituary','twin cities',
                        'minneapolis','minnesota','richfield','bloomington','edina','st paul']
                if not any(j in n.lower() for j in junk):
                    names_found.append(n)
    return names_found
```

## Storage Pattern

Store as `pending_export` status with source `obituary_survivor` or `obituary_commenter`:

```sql
INSERT INTO lead_scraper.oliabo_leads 
(city, full_name, source, notes, quality_score, status)
VALUES (
  'Edina',
  'Daniel Latham',
  'obituary_survivor',
  'Ruth Latham obituary son — Ruth M. Latham, Richfield MN obituary via morrisnilsen.com',
  30,
  'pending_export'
);
```

Name-only leads get score 30. When Meghan's pipeline enriches them with an email, they get promoted to `ready_to_send`.

## Real-World Example (June 10, 2026)

From 4 obituaries on morrisnilsen.com, extracted 45 names:

- **Charles Kiesling Sr** → survivors: wife, children. Commenters: Paul Massmann, Gerald Gardner (USS Collett shipmate)
- **Ruth M. Latham** → survivors: Daniel Latham, Mark Latham, Megan Norman, Tyler Latham. All Richfield-area
- **Lowell Jungers** → 15+ survivors including Gail Jungers (wife of 39 years), Ross Jungers, Alane Madsen. Siblings: Linda, Jill, David, Timothy, Michael, Kim, Debbie, Jenny. Commenters: Val Plagge, Laura Spande, Dan Pieper, Dan Trost
- **Glenn Morris Edberg** → survivors: Jeff Edberg, Cheryl Pasquarella, Debbie Bell, Lori Rieckhoff. All Edina-area
- **Tara Faye Engman** → 16+ survivors including Angela Engman (mother), Faye Sprecker, + extended family/friends

## Pitfalls

1. **Older obituaries** — pages stay up for years. Check the death date before extracting. People from 2014 obituaries may have moved.
2. **Funeral home sites are JS-rendered** — many won't return HTML from curl. Morris Nilsen works because it returns server-rendered HTML.
3. **Deceased names** — the obituary is about the dead person. Double-check you're extracting SURVIVORS, not the deceased.
4. **Duplicate names** — same person can appear in multiple obituaries (e.g. Val Plagge commented on both Charles Kiesling AND Lowell Jungers). Dedup by name + city.
5. **Name-only leads** — these are starting points. Without email/phone they go to `pending_export` for Meghan's enrichment pipeline.
