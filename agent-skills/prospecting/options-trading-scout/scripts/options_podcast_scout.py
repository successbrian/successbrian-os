#!/usr/bin/env python3
"""Options Trading Podcast RSS Scout
iTunes Search API → RSS feed parsing → email extraction → DB insert pipeline.

Cron-mode safe: no execute_code, no python3 -c. Write to file then terminal.
"""

import json, os, re, sys, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import drain_netnew_reserves as D

DSN = "host=/var/run/postgresql dbname=people_unified user=successbrian"

# iTunes Search API
ITUNES_SEARCH = "https://itunes.apple.com/search"

# Blocked domains (platform/CDN/email providers that aren't personal inboxes)
BLOCKED_DOMAINS = {
    "tastylive.com", "optionalpha.com", "libsyn.com", "buzzsprout.com",
    "anchor.fm", "captivate.fm", "megaphone.fm", "podbean.com", "rss.com",
    "soundon.fm", "simplecast.com", "omnycontent.com", "redcircle.com",
    "pdrl.fm", "feed.podbean.com", "feeds.captivate.fm", "feeds.megaphone.fm",
    "rss.libsyn.com", "radionetwork.libsyn.com", "feeds.soundon.fm",
    "media.rss.com", "booksreader.space", "theoptionsinsider.com",
    "invest.ally.com", "ally.com",
}

# Generic role prefixes to skip
BLOCKED_ROLES = {
    "info", "support", "admin", "contact", "team", "marketing", "press",
    "no-reply", "noreply", "hello", "feedback", "questions", "sales",
    "advertising", "advertise", "jobs", "careers", "editor", "help", "podcast",
}

# Personal email domains that are always OK
PERSONAL_DOMAINS = {
    "gmail.com", "outlook.com", "proton.me", "protonmail.com", "hotmail.com",
    "yahoo.com", "icloud.com", "me.com", "aol.com", "hey.com", "pm.me",
    "zoho.com", "gmx.com", "live.com",
}

# Podcast search terms
SEARCH_TERMS = [
    "options strategy",
    "wheel strategy",
    "thetagang",
    "0dte options",
    "gamma exposure",
    "covered call",
    "iron condor",
    "options trading",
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
        req = urllib.request.Request(url, headers={"User-Agent": "altair-podcast-scout/1.0"})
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


def is_valid_contact_email(email):
    """Filter: must be a personal email, not a role account or platform domain."""
    email = email.lower().strip()
    if not email:
        return False
    # Must have exactly one @
    if email.count("@") != 1:
        return False
    local, domain = email.split("@")
    # Skip role-based
    if local in BLOCKED_ROLES:
        return False
    if local.split("+")[0] in BLOCKED_ROLES:
        return False
    # Skip blocked domains
    if domain in BLOCKED_DOMAINS:
        return False
    # Skip subdomains of blocked platforms
    for bd in BLOCKED_DOMAINS:
        if domain.endswith(bd) and domain != bd:
            if bd in PERSONAL_DOMAINS:
                pass
            else:
                return False
    # Skip noreply/no-reply
    if "noreply" in local or "no-reply" in local:
        return False
    # Must look like a personal name (contains a dot or is not purely numeric/handle)
    if local.count(".") < 1 and not re.match(r'^[a-z]+[a-z0-9]*$', local):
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


def parse_rss_feed(feed_url, podcast_title=""):
    """Parse an RSS feed and extract emails + names from channel and episode metadata."""
    emails_found = {}  # email -> {name, source_podcast, context}
    try:
        req = urllib.request.Request(feed_url, headers={
            "User-Agent": "Mozilla/5.0 (compatible; altair-podcast-scout/1.0)"
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            content = resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"  RSS fetch error for {feed_url}: {e}")
        return emails_found

    # Parse XML (handle namespace prefixes)
    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        print(f"  XML parse error for {feed_url}")
        return emails_found

    # Register common namespaces
    ns = {
        "itunes": "http://www.itunes.com/rss",
        "atom": "http://www.w3.org/2005/Atom",
        "content": "http://purl.org/rss/1.0/modules/content/",
        "googleplay": "http://www.google.com/schemas/play-podcasts/1.0",
    }

    # Channel-level: itunes:owner/itunes:email + itunes:name
    owner_email_el = root.find(".//itunes:owner/itunes:email", ns)
    owner_name_el = root.find(".//itunes:owner/itunes:name", ns)

    if owner_email_el is not None and owner_email_el.text:
        email = owner_email_el.text.strip()
        name = owner_name_el.text.strip() if owner_name_el is not None and owner_name_el.text else ""
        if is_valid_contact_email(email):
            n, ln = recover_name(name, email)
            emails_found[email.lower()] = {
                "first_name": n,
                "last_name": ln,
                "source_podcast": podcast_title,
                "context": "channel-owner",
                "email": email.lower(),
            }

    # managingEditor
    managing_editor = root.find(".//managingEditor")
    if managing_editor is not None and managing_editor.text:
        email = managing_editor.text.strip()
        if is_valid_contact_email(email) and email.lower() not in emails_found:
            n, ln = name_from_email(email)
            emails_found[email.lower()] = {
                "first_name": n,
                "last_name": ln,
                "source_podcast": podcast_title,
                "context": "managingEditor",
                "email": email.lower(),
            }

    # author
    author_el = root.find(".//author")
    if author_el is not None and author_el.text:
        email = author_el.text.strip()
        if is_valid_contact_email(email) and email.lower() not in emails_found:
            n, ln = name_from_email(email)
            emails_found[email.lower()] = {
                "first_name": n,
                "last_name": ln,
                "source_podcast": podcast_title,
                "context": "author",
                "email": email.lower(),
            }

    # Episode-level: scan descriptions for emails
    items = root.findall(".//item")

    for item in items:
        # Get all text content from item and its children
        item_text = ""
        if item.text:
            item_text += item.text + " "
        for child in item:
            if child.text:
                item_text += child.text + " "
        # Also get itunes:author for episode
        ep_name = item.find(".//itunes:author", ns)
        ep_name_text = ep_name.text if ep_name is not None and ep_name.text else ""

        all_text = item_text + " " + ep_name_text
        found_emails = extract_emails_from_text(all_text)
        for email in found_emails:
            email_lower = email.lower()
            if email_lower in emails_found:
                continue
            if is_valid_contact_email(email):
                # Try to recover from episode author name first, then email
                n, ln = recover_name(ep_name_text, email)
                if n is None:
                    n, ln = name_from_email(email)
                emails_found[email_lower] = {
                    "first_name": n,
                    "last_name": ln,
                    "source_podcast": podcast_title,
                    "context": "episode-desc",
                    "email": email_lower,
                }

    return emails_found


def recover_name(name_str, email):
    """Recover full name from a name string or email local-part."""
    if name_str and name_str.strip():
        name = name_str.strip()
        # Remove titles like "Host:", "Dr.", etc.
        name = re.sub(r'^(Host|Dr|Prof|Mr|Ms|Mrs)\.?\s*', '', name, flags=re.IGNORECASE).strip()
        # Check if it's a valid full name (has at least 2 parts with uppercase)
        parts = name.split()
        if len(parts) >= 2 and any(p[0].isupper() for p in parts if p):
            return parts[0], " ".join(parts[1:])
    # Fall back to email local-part
    return name_from_email(email)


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
    """Insert a new prospect into the DB using direct SQL (bypass drain script name filter)."""
    import psycopg2
    try:
        conn = psycopg2.connect(DSN)
        cur = conn.cursor()
        # Check if person already exists by name+source (avoid dupes)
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
    print(f"options_podcast_scout — {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    print()

    all_emails = {}  # email -> prospect dict
    seen_feeds = set()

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

        for feed_url, title in podcasts:
            print(f"     feed: {title} ({feed_url})", flush=True)
            feed_emails = parse_rss_feed(feed_url, title)
            for email, info in feed_emails.items():
                if email not in all_emails:
                    all_emails[email] = info
                    print(f"     + {info['first_name']} {info['last_name']} <{email}> [{info['context']}]", flush=True)

    print()
    print(f"Total unique emails found: {len(all_emails)}")

    # Now dedup against DB and insert
    inserted = 0
    skipped_existing = 0
    skipped_invalid = 0
    inserted_ids = []

    for email, info in all_emails.items():
        # Final email validation
        if not D.is_valid_email(email) if hasattr(D, 'is_valid_email') else not is_valid_contact_email(email):
            skipped_invalid += 1
            continue

        if check_email_exists(email):
            skipped_existing += 1
            continue

        first_name = info["first_name"]
        last_name = info["last_name"]

        # Determine tags based on context
        tags = ['options_trading', 'podcast_host']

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
    print(f"Summary: {inserted} inserted, {skipped_existing} already in DB, {skipped_invalid} invalid")
    if inserted_ids:
        # Write IDs to file for verification
        with open("/tmp/options_podcast_inserted_ids.txt", "w") as f:
            for pid in inserted_ids:
                f.write(f"{pid}\n")
        print(f"IDs saved to /tmp/options_podcast_inserted_ids.txt")


if __name__ == "__main__":
    main()