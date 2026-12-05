# RSS Parsing Techniques for Podcast Feeds

## Overview
When extracting emails from podcast RSS feeds, proper namespace handling is crucial. This document outlines effective techniques for parsing various podcast RSS formats.

## Key Namespaces
Podcast RSS feeds commonly use these namespaces:
- iTunes: `http://www.itunes.com/dtds/podcast-1.0.dtd`
- Atom: `http://www.w3.org/2005/Atom`
- Content: `http://purl.org/rss/1.0/modules/content/`

## Python Parsing Example
```python
import xml.etree.ElementTree as ET
import urllib.request
import re

def parse_feed(feed_url):
    """Parse RSS feed and extract emails with proper namespace handling."""
    try:
        req = urllib.request.Request(feed_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            content = response.read()
        
        root = ET.fromstring(content)
        emails_found = set()
        
        # Define namespaces
        namespaces = {
            'itunes': 'http://www.itunes.com/dtds/podcast-1.0.dtd',
            'atom': 'http://www.w3.org/2005/Atom',
            'content': 'http://purl.org/rss/1.0/modules/content/'
        }
        
        # Channel-level: itunes:owner/email and itunes:owner/name
        for owner in root.findall('.//itunes:owner', namespaces):
            email_elem = owner.find('itunes:email', namespaces)
            name_elem = owner.find('itunes:name', namespaces)
            if email_elem is not None and email_elem.text:
                email = email_elem.text.strip().lower()
                name = name_elem.text.strip() if name_elem is not None and name_elem.text else None
                # Further validation would go here
                emails_found.add((email, name, 'itunes_owner'))
        
        # Channel-level: managingEditor, author
        for elem in root.findall('.//managingEditor') + root.findall('.//author'):
            if elem.text:
                # Extract emails from text
                emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', elem.text)
                for email in emails:
                    emails_found.add((email.lower(), None, 'managingEditor/author'))
        
        # Episode-level: scan descriptions for emails
        for item in root.findall('.//item'):
            # Check description
            desc = item.find('description')
            if desc is not None and desc.text:
                emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', desc.text)
                for email in emails:
                    emails_found.add((email.lower(), None, 'episode_description'))
            
            # Check iTunes summary
            for field in ['{http://www.itunes.com/dtds/podcast-1.0.dtd}summary', 
                         'content:encoded', 
                         '{http://purl.org/rss/1.0/modules/content/}encoded']:
                elem = item.find(field)
                if elem is not None and elem.text:
                    emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', elem.text)
                    for email in emails:
                        emails_found.add((email.lower(), None, field))
        
        return emails_found
    except Exception as e:
        print(f"Error parsing {feed_url}: {e}")
        return set()

# Usage
feeds = [
    "https://media.rss.com/thetagang/feed.xml",
    "https://rss.libsyn.com/shows/36482/destinations/94777.xml",
    # ... other feeds
]

all_emails = set()
for feed in feeds:
    emails = parse_feed(feed)
    all_emails.update(emails)
```

## Best Practices
1. Always handle namespaces explicitly when parsing podcast RSS feeds
2. Check multiple locations for emails: channel-level (itunes:owner, managingEditor, author) and episode-level (descriptions)
3. Validate emails against blocked domains and generic roles before insertion
4. Deduplicate emails by lowercasing before comparison
5. Parse names from email local-part when names aren't available in the feed