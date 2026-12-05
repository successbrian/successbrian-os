#!/usr/bin/env python3
"""
HN Blog Scout Phase 1: Extract prospects from HN user profiles and insert into DB.
Effective when Reddit/Twitter/SearXNG are blocked.
"""
import sys
sys.path.insert(0, '/home/successbrian/.hermes/profiles/altair/skills/prospecting/blog-lead-scouting/scripts')
import blog_scout_hn as bs
import requests, json, time, psycopg2
from concurrent.futures import ThreadPoolExecutor, as_completed

def extract_name_from_email(email):
    """Simple fallback to extract name from email local part."""
    local = email.split('@')[0]
    # Handle common patterns: firstname.lastname, firstname-lastname, firstname_lastname
    for sep in ['.', '-', '_']:
        if sep in local:
            parts = local.split(sep)
            if len(parts) >= 2:
                # Clean up parts: only keep alphabetic parts longer than 1 char
                parts = [p.strip() for p in parts if p.strip() and len(p.strip()) > 1 and p.strip().isalpha()]
                if len(parts) >= 2:
                    return parts[0].capitalize(), parts[1].capitalize()
    # If no separator or not enough parts, try to split on case changes
    # This is very basic - just for fallback
    if len(local) >= 3:
        # Simple heuristic: if starts with uppercase letter followed by lowercase
        if local[0].isupper() and len(local) >= 2:
            # Find first lowercase letter after initial uppercase
            for i in range(1, len(local)):
                if local[i].islower():
                    # Try splitting here
                    first = local[:i]
                    rest = local[i:]
                    if first.isalpha() and rest.isalpha() and len(first) >= 1 and len(rest) >= 2:
                        return first.capitalize(), rest.capitalize()
    return None, None

def main():
    print("=== HN Blog Scout Phase 1: Profile Extraction ===")
    
    # Use the same posts as the original script
    all_authors = set()
    for post_id in [bs.TARGET_POST_ID] + bs.EXTRA_POSTS:
        print(f"Fetching commenters from post {post_id}...")
        authors = bs.get_hn_commenters(post_id, max_pages=5)
        print(f"  Found {len(authors)} commenters")
        all_authors.update(authors)
    
    print(f"\nTotal unique commenters: {len(all_authors)}")
    
    # Fetch HN profiles in parallel
    print("\nFetching HN profiles...")
    prospects = []
    def fetch_hn_profile(username):
        url = f"{bs.HN_FIREBASE}/user/{username}.json"
        return bs.fetch_json(url)
    
    with ThreadPoolExecutor(max_workers=10) as ex:
        futures = {ex.submit(fetch_hn_profile, u): u for u in all_authors}
        for future in as_completed(futures):
            username = futures[future]
            profile = future.result()
            if not profile:
                continue
            about = profile.get('about', '')
            if about:
                # Use the proven extract_emails function
                emails = bs.extract_emails(about)
                for email in emails:
                    # Try to get name from about field
                    fname, lname = bs.extract_name_from_about(about)
                    if not fname or not lname:
                        # Fallback to email local part
                        fname, lname = extract_name_from_email(email)
                    if fname and lname:
                        prospects.append((fname, lname, email, username))
                        print(f"  Found: {fname} {lname} | {email} | {username}")
                    else:
                        print(f"  {username}: email {email} (no name extracted)")
            else:
                print(f"  {username}: no about field")
    
    print(f"\nPhase 1 complete: Found {len(prospects)} prospects with names and emails")
    
    # Connect to DB and insert new prospects
    print("\nConnecting to database...")
    conn = psycopg2.connect(host='/var/run/postgresql', user='successbrian', dbname='people_unified')
    
    # Insert new prospects
    inserted = 0
    for fname, lname, email, hn_username in prospects:
        try:
            cur = conn.cursor()
            # Check if email already exists
            cur.execute("SELECT id FROM people.emails WHERE lower(email) = lower(%s) LIMIT 1", (email,))
            email_exists = cur.fetchone()
            if email_exists:
                print(f"  SKIP (email exists): {fname} {lname} | {email}")
                continue
            
            # Check if (first_name, last_name) with source='blog-scout' already exists
            cur.execute("SELECT id FROM people.people WHERE first_name=%s AND last_name=%s AND source='blog-scout' LIMIT 1", (fname, lname))
            name_exists = cur.fetchone()
            if name_exists:
                print(f"  SKIP (name exists): {fname} {lname} | {email}")
                continue
            
            # Insert new person
            cur.execute(
                "INSERT INTO people.people (first_name, last_name, source, tags, status) VALUES (%s, %s, 'blog-scout', ARRAY['blogger'], 'new') RETURNING id",
                (fname, lname)
            )
            pid = cur.fetchone()[0]
            # Insert email
            cur.execute("INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout') ON CONFLICT DO NOTHING", (pid, email))
            conn.commit()
            inserted += 1
            print(f"  INSERTED: {fname} {lname} | {email}")
        except Exception as e:
            print(f"  ERROR inserting {fname} {lname}: {e}")
            conn.rollback()
    
    print(f"\n=== Results ===")
    print(f"Total prospects found: {len(prospects)}")
    print(f"Successfully inserted: {inserted}")
    
    conn.close()

if __name__ == '__main__':
    main()