#!/usr/bin/env python3
"""
Improved Options Trading Podcast RSS Scout - Guest-focused
iTunes Search API → RSS feed parsing → guest email extraction from episodes → DB insert
Focus: Extract GUEST emails from episode descriptions (not just host emails)
Strict filtering: only personal domains, block corporate/platform emails
"""

import json, os, re, sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import drain_netnew_reserves as D

DSN = "host=/var/run/postgresql dbname=people_unified user=successbrian"

# iTunes Search API
ITUNES_SEARCH = "https://itunes.apple.com/search"

# PERSONAL email domains ONLY (block everything else)
PERSONAL_DOMAINS = {
    "gmail.com", "outlook.com", "proton.me", "protonmail.com", "hotmail.com",
    "yahoo.com", "icloud.com", "me.com", "aol.com", "hey.com", "pm.me",
    "zoho.com", "gmx.com", "live.com"
}

# Block ALL corporate/platform domains (even if they appear in personal domain list as subdomain)
BLOCKED_DOMAINS = {
    # Platforms
    "tastylive.com", "optionalpha.com", "libsyn.com", "buzzsprout.com",
    "anchor.fm", "captivate.fm", "megaphone.fm", "podbean.com", "rss.com",
    "soundon.fm", "simplecast.com", "omnycontent.com", "redcircle.com",
    "pdrl.fm", "feed.podbean.com", "feeds.captivate.fm", "feeds.megaphone.fm",
    "rss.libsyn.com", "radionetwork.libsyn.com", "feeds.soundon.fm",
    "media.rss.com", "booksreader.space",
    # Corporate/media
    "bloomberg.net", "nbc.ca", "themacrocompass.com", "farmlandlp.com",
    "onfinance.org", "thequant.ca", "echo.com", "purdue.edu", "uark.edu",
    "mit.edu", "harvard.edu", "stanford.edu", "linkedin.com",
    # Known podcast networks/production
    "maxmedianetwork.com", "whyy.org", "npr.org", "wbez.org", "wfmt.com",
    # Specific show/production emails seen as false positives
    "thetagang.com", "optionswealthacademy.com", "10minutestocktrader.com",
    "rcm-x.com", "catalystmf.com", "gluskinsheff.com", "gpvltd.com"
}

# Generic role prefixes to skip
BLOCKED_ROLES = {
    "info", "support", "admin", "contact", "team", "marketing", "press",
    "no-reply", "noreply", "hello", "feedback", "questions", "sales",
    "advertising", "advertise", "jobs", "careers", "editor", "help", "podcast",
    "host", "hosts", "guest", "guests", "producer", "production"
}

# Personal email domains that are always OK (already defined above)
# PERSONAL_DOMAINS set above

# Podcast search terms - focus on options trading shows likely to have guests
SEARCH_TERMS = [
    "options trading",
    "options strategy", 
    "wheel strategy",
    "thetagang",
    "0dte options",
    "gamma exposure",
    "income trading",
    "options profits",
    "theta gang",
    "cash secured put",
    "credit spread",
    "short strangle",
    "put credit spread",
    "call credit spread",
    "volatility arbitrage",
    "theta decay",
    "covered call",
    "iron condor",
    "options analytics",
    "options risk",
    "options backtest",
    "options screener"
]

def itunes_search(term, limit=10):
    """Search iTunes for podcasts matching the term."""
    params = urllib.parse.urlencode({
        "term": term,
        "entity": "podcast",
        "limit": limit,
        "country": "US",
    })
    url = f"{ITUNES_SEARCH}?{params}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "altair-improved-podcast-scout/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
            return data.get("resultCount", 0), data.get("results", [])
    except Exception as e:
        print(f"  iTunes search error for '{term}': {e}")
        return 0, []

def extract_emails_from_text(text):
    """Extract all email addresses from a text string."""
    email_re = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
    return email_re.findall(text)

def is_personal_domain_email(email):
    """Check if email is from a personal domain (not corporate/platform)."""
    email = email.lower().strip()
    if not email or "@" not in email:
        return False
    local, domain = email.split("@", 1)
    
    # Must be in PERSONAL_DOMAINS exactly (not subdomain)
    if domain not in PERSONAL_DOMAINS:
        return False
        
    # Block role-based locals
    if local in BLOCKED_ROLES:
        return False
    if local.split("+")[0] in BLOCKED_ROLES:
        return False
        
    # Block noreply/no-reply
    if "noreply" in local or "no-reply" in local:
        return False
        
    # Require dot, underscore, or hyphen in local-part (indicates personal name format)
    if not (("." in local) or ("_" in local) or ("-" in local)):
        # Single token like "johndoe" - could be handle, reject unless we can verify it's a name
        # But let's be strict: require separator for personal name
        return False
        
    # Block obvious show/podcast names in local-part
    show_indicators = [
        "option", "options", "trade", "trading", "theta", "gamma", "wheel", 
        "call", "put", "spread", "strangle", "condor", "income", "profit",
        "money", "secret", "question", "today", "daily", "weekly", "monthly",
        "show", "podcast", "episode", "live", "chat", "talk"
    ]
    local_lower = local.lower()
    if any(indicator in local_lower for indicator in show_indicators):
        # Additional check: if it's a clear show name like "fivegoodquestions", reject
        # But allow if it looks like a person name with separators (e.g., "john.options" might be ok)
        # Let's be conservative: reject if it contains show terms AND doesn't look like a real name
        # For now, just reject anything with show terms in local-part to be safe
        return False
        
    return True

def name_from_email(email):
    """Recover first/last name from email local-part."""
    local = email.split("@")[0].lower()
    # Split on dots, underscores, hyphens
    parts = re.split(r'[._-]+', local)
    parts = [p for p in parts if p and not p.isdigit() and len(p) > 1]
    if len(parts) >= 2:
        first = parts[0].capitalize()
        last = parts[-1].capitalize()
        return first, last
    elif len(parts) == 1:
        # Single token — capitalize as first name, unknown last
        return parts[0].capitalize(), "Unknown"
    return None, None

def parse_rss_feed_for_guests(feed_url, podcast_title=""):
    """Parse RSS feed and extract GUEST emails from episode descriptions."""
    guest_emails = {}  # email -> {first_name, last_name, source_podcast, context}
    try:
        req = urllib.request.Request(feed_url, headers={
            "User-Agent": "Mozilla/5.0 (compatible; altair-improved-podcast-scout/1.0)"
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            content = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"  RSS fetch error for {feed_url}: {e}")
        return guest_emails

    # Parse XML
    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        print(f"  XML parse error for {feed_url}")
        return guest_emails

    # Register common namespaces
    ns = {
        "itunes": "http://www.itunes.com/rss",
        "atom": "http://www.w3.org/2005/Atom",
        "content": "http://purl.org/rss/1.0/modules/content/",
        "googleplay": "http://www.google.com/schemas/play-podcasts/1.0",
    }

    # Process each episode for guest emails in descriptions
    items = root.findall(".//item")
    
    for item in items:
        # Get episode title for context
        title_el = item.find("title")
        episode_title = title_el.text if title_el is not None and title_el.text else ""
        
        # Get episode description (may be in <description> or <content:encoded>)
        desc_el = item.find("description")
        content_el = item.find("content:encoded", ns)
        
        episode_text = ""
        if desc_el is not None and desc_el.text:
            episode_text += desc_el.text + " "
        if content_el is not None and content_el.text:
            episode_text += content_el.text + " "
        if episode_title:
            episode_text += episode_title + " "
        
        # Extract emails from episode text
        found_emails = extract_emails_from_text(episode_text)
        for email in found_emails:
            email_lower = email.lower()
            if email_lower in guest_emails:
                continue
                
            if is_personal_domain_email(email):
                # Try to recover name from nearby text or email
                # For simplicity, use email local-part for name recovery
                first, last = name_from_email(email)
                if first and last and first != "Unknown":
                    guest_emails[email_lower] = {
                        "first_name": first,
                        "last_name": last,
                        "source_podcast": podcast_title,
                        "context": f"guest-{episode_title[:50]}" if episode_title else "episode-guest",
                        "email": email_lower
                    }

    return guest_emails

def check_email_exists(email):
    """Check if email already exists in people.emails."""
    import psycopg2
    try:
        conn = psycopg2.connect(DSN)
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM people.emails WHERE lower(email) = %s LIMIT 1", (email.lower(),))
        result = cur.fetchone()
        conn.close()
        return result is not None
    except Exception as e:
        print(f"  DB check error: {e}")
        return False

def insert_prospect(first_name, last_name, email, tags, extra_data=None):
    """Insert a new prospect into the DB."""
    import psycopg2
    try:
        conn = psycopg2.connect(DSN)
        cur = conn.cursor()
        # Check if person already exists by name+source
        cur.execute(
            "SELECT id FROM people.people WHERE first_name=%s AND last_name=%s AND source=%s LIMIT 1",
            (first_name, last_name, "options-scout")
        )
        existing = cur.fetchone()
        if existing:
            pid = existing[0]
            cur.execute(
                "INSERT INTO people.emails (person_id, email, source, email_type) VALUES (%s, %s, %s, 'personal') ON CONFLICT DO NOTHING",
                (pid, email, "options-scout")
            )
            conn.commit()
            conn.close()
            return pid, "secondary-email"
        
        # Insert new person
        cur.execute(
            "INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email, extra_data, created_date) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, NOW()) RETURNING id",
            (first_name, last_name, "options-scout", tags, "new", email, json.dumps(extra_data or {}))
        )
        pid = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO people.emails (person_id, email, source, email_type) VALUES (%s, %s, %s, 'personal') ON CONFLICT DO NOTHING",
            (pid, email, "options-scout")
        )
        conn.commit()
        conn.close()
        return pid, "inserted"
    except psycopg2.IntegrityError:
        conn.rollback()
        conn.close()
        return None, "duplicate"
    except Exception as e:
        print(f"  Insert error for {email}: {e}")
        try:
            conn.rollback()
            conn.close()
        except:
            pass
        return None, "error"

def main():
    print(f"improved_podcast_scout — {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    print("Focus: Extracting GUEST emails from episode descriptions (not just hosts)")
    print(f"Personal domains only: {sorted(PERSONAL_DOMAINS)}")
    print()

    all_emails = {}  # email -> prospect dict
    seen_feeds = set()
    total_podcasts_checked = 0

    for term in SEARCH_TERMS:
        print(f"  iTunes search: '{term}'", flush=True)
        count, results = itunes_search(term, limit=10)
        time.sleep(1)
        
        podcasts = []
        for r in results:
            feed_url = r.get("feedUrl")
            if feed_url and feed_url not in seen_feeds:
                seen_feeds.add(feed_url)
                podcasts.append((feed_url, r.get("trackName", r.get("collectionName", ""))))
        
        if not podcasts:
            print(f"     no feeds")
            continue
            
        total_podcasts_checked += len(podcasts)
        print(f"     found {len(podcasts)} new feeds")
        
        for feed_url, title in podcasts:
            print(f"     processing: {title} ({feed_url})", flush=True)
            guest_emails = parse_rss_feed_for_guests(feed_url, title)
            for email, info in guest_emails.items():
                if email not in all_emails:
                    all_emails[email] = info
                    print(f"     + {info['first_name']} {info['last_name']} <{email}> [{info['context']}]", flush=True)

    print()
    print(f"Total podcasts checked: {total_podcasts_checked}")
    print(f"Total unique guest emails found: {len(all_emails)}")
    
    # Now dedup against DB and insert
    inserted = 0
    skipped_existing = 0
    skipped_invalid = 0
    inserted_ids = []
    
    for email, info in all_emails.items():
        # Final validation
        if not is_personal_domain_email(email):
            skipped_invalid += 1
            continue
            
        if check_email_exists(email):
            skipped_existing += 1
            continue
            
        first_name = info["first_name"]
        last_name = info["last_name"]
        
        tags = ['options_trading', 'podcast_guest']
        extra_data = {
            "podcast": info["source_podcast"],
            "context": info["context"],
        }
        
        pid, status = insert_prospect(first_name, last_name, email, tags, extra_data)
        if pid:
            inserted += 1
            inserted_ids.append(pid)
            print(f"  INSERTED id={pid}: {first_name} {last_name} <{email}> ({status})")
        else:
            print(f"  SKIP/DUP: {first_name} {last_name} <{email}>")
    
    print()
    print(f"Summary: {inserted} inserted, {skipped_existing} already in DB, {skipped_invalid} invalid (non-personal or show names)")
    
    if inserted_ids:
        with open("/tmp/improved_podcast_inserted_ids.txt", "w") as f:
            for pid in inserted_ids:
                f.write(f"{pid}\\n")
        print(f"IDs saved to /tmp/improved_podcast_inserted_ids.txt")

if __name__ == "__main__":
    main()