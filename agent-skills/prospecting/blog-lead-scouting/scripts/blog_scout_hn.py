#!/usr/bin/env python3
"""
HN Blog Scout — Extract blog-scout prospects from Hacker News.

Usage:
    python3 blog_scout_hn.py

Mines HN "Ask HN: share your personal blog" posts and related threads,
extracts commenter HN profiles, validates emails, and checks the DB
for duplicates before yielding new prospects.

Output: /tmp/hn_blog_prospects.json — list of {first_name, last_name, email, hn_username}
"""
import requests, re, json, time
from concurrent.futures import ThreadPoolExecutor, as_completed

HN_ALGOLIA = "https://hn.algolia.com/api/v1/search"
HN_FIREBASE = "https://hacker-news.firebaseio.com/v0"
HEADERS = {'User-Agent': 'Mozilla/5.0 (blog-scout-agent)'}

TARGET_POST_ID = 36575081  # "Could you share your personal blog here?"
EXTRA_POSTS = [38892150, 14900376, 13966190, 42685534, 23312339, 23514682]

SKIP_DOMAINS = ['twitter.com', 'x.com', 'github.com', 'google.com', 'w3.org',
                'wikipedia', 'amazon', 'keybase', 'linkedin', 'hachyderm',
                'bluesky', 'bsky', 'reddit.com', 'youtube.com', 'youtu.be',
                'instagram.com', 'hacker-news', 'hn.', 'facebook.com']

BAD_EMAIL_PREFIXES = [
    'noreply@', 'bounce@', 'support@', 'admin@', 'info@', 'webmaster@',
    'hostmaster@', 'postmaster@', 'web@', 'hello@', 'kontakt@', 'comments@'
]


def fetch_json(url, timeout=10):
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        return r.json()
    except:
        return None

def fetch_html(url, timeout=10):
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout, allow_redirects=True)
        return r.text
    except:
        return None

def extract_emails(text):
    if not text: return []
    raw = re.findall(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}', text)
    valid = []
    for e in raw:
        if '..' in e: continue
        domain = e.split('@')[-1]
        if re.match(r'^[\d.]+$', domain): continue
        if 'css' in domain: continue
        if any(b in e.lower() for b in BAD_EMAIL_PREFIXES): continue
        if domain.endswith('.social'): continue
        valid.append(e)
    return valid

def clean_hn_html(text):
    if not text: return ""
    text = text.replace('&#x2F;', '/').replace('&#x27;', "'").replace('&quot;', '"')
    text = text.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', text)).strip()

def extract_blog_urls_from_comment(html_text):
    if not html_text: return []
    urls = set()
    for h in re.findall(r'href="([^"]+)"', html_text):
        h = h.replace('&#x2F;', '/').replace('&amp;', '&').replace('&#x27;', "'")
        urls.add(h)
    for u in re.findall(r'https?://[^\s<>"\)\]]+', html_text):
        urls.add(u)
    blog_urls = [u for u in sorted(urls) if 'http' in u and not any(d in u for d in SKIP_DOMAINS)]
    return blog_urls

def extract_name_from_about(about):
    if not about: return None, None
    m = re.match(r'.*[Hh]i[,\s]+I\'?m\s+(\w+)\s+(\w+)', about)
    if m: return m.group(1), m.group(2)
    m = re.search(r'[Nn]ame:?\s*([A-Z][a-z]+)\s+([A-Z][a-z]+)', about)
    if m: return m.group(1), m.group(2)
    m = re.match(r'^([A-Z][a-z]+)\s+([A-Z][a-z]+)\s+[-–]', about)
    if m: return m.group(1), m.group(2)
    return None, None

def extract_name_from_html(html):
    if not html: return None, None
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.DOTALL):
        try:
            data = json.loads(m.group(1))
            if isinstance(data, dict):
                author = data.get('author', {})
                if isinstance(author, dict):
                    name = author.get('name', '')
                    if name:
                        parts = name.split()
                        if len(parts) >= 2: return parts[0], ' '.join(parts[1:])
        except: pass
    title = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE | re.DOTALL)
    if title:
        t = re.sub(r'<[^>]+>', '', title.group(1)).strip()
        m = re.match(r'^([A-Z][a-z]+)\s+([A-Z][a-z]+)\s*[|–-]', t)
        if m: return m.group(1), m.group(2)
    return None, None

def check_db_duplicate(email):
    try:
        import psycopg2
        conn = psycopg2.connect(host='/var/run/postgresql', user='successbrian', dbname='people_unified', connect_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM people.people p JOIN people.emails e ON e.person_id=p.id WHERE e.email=%s", (email,))
        result = cur.fetchone()
        conn.close()
        return result is not None
    except:
        return False

def get_hn_commenters(post_id, max_pages=20):
    """Get unique comment author usernames from an HN story via Algolia API."""
    authors = set()
    for page in range(max_pages):
        url = f"{HN_ALGOLIA}?tags=comment&numericFilters=story_id={post_id}&hitsPerPage=50&page={page}"
        data = fetch_json(url)
        if not data: break
        hits = data.get('hits', [])
        if not hits: break
        for h in hits:
            a = h.get('author', '')
            if a: authors.add(a)
        time.sleep(0.5)
    return authors

def get_comment_blog_urls(post_id, max_comments=100):
    story = fetch_json(f"{HN_FIREBASE}/item/{post_id}.json")
    if not story: return []
    kids = story.get('kids', [])
    results = []
    for kid_id in kids[:max_comments]:
        item = fetch_json(f"{HN_FIREBASE}/item/{kid_id}.json")
        if item and item.get('type') == 'comment':
            author = item.get('by', '')
            text = item.get('text', '')
            urls = extract_blog_urls_from_comment(text)
            if urls:
                results.append((author, urls, clean_hn_html(text)[:200]))
        time.sleep(0.2)
    return results

def check_website_for_emails(url, timeout=8):
    html = fetch_html(url, timeout=timeout)
    if not html: return []
    emails = extract_emails(html)
    if not emails:
        for path in ['/contact', '/about']:
            page = fetch_html(url.rstrip('/') + path, timeout=timeout)
            if page:
                emails = extract_emails(page)
                if emails: return emails
    return emails

def main():
    all_prospects = []
    seen_emails = set()

    print("Phase 1: HN profile extraction")
    for post_id in [TARGET_POST_ID] + EXTRA_POSTS:
        authors = get_hn_commenters(post_id, max_pages=20)
        print(f"  Post {post_id}: {len(authors)} commenters")
        authors_list = list(authors)
        for i in range(0, len(authors_list), 25):
            batch = authors_list[i:i+25]
            with ThreadPoolExecutor(max_workers=15) as ex:
                futures = {ex.submit(fetch_json, f"{HN_FIREBASE}/user/{u}.json"): u for u in batch}
                for future in as_completed(futures):
                    username = futures[future]
                    profile = future.result()
                    if not profile: continue
                    about_raw = profile.get('about', '')
                    if not about_raw: continue
                    about_clean = clean_hn_html(about_raw)
                    for email in extract_emails(about_raw):
                        if email.lower() in seen_emails or check_db_duplicate(email): continue
                        fname, lname = extract_name_from_about(about_clean)
                        if not fname:
                            local = email.split('@')[0]
                            parts = [p for p in re.split(r'[._-]', local) if p and len(p) > 1]
                            if len(parts) >= 2 and parts[0][0].isupper():
                                fname, lname = parts[0].capitalize(), parts[1].capitalize()
                        if fname and lname:
                            seen_emails.add(email.lower())
                            all_prospects.append({
                                'first_name': fname, 'last_name': lname, 'email': email,
                                'hn_username': username, 'source_type': 'hn_profile'
                            })
                            print(f"    {fname} {lname} | {email}")
            time.sleep(1.5)

    print("\nPhase 2: Blog website contacts from HN comments")
    for post_id in [TARGET_POST_ID] + EXTRA_POSTS:
        blog_prospects = get_comment_blog_urls(post_id, max_comments=50)
        print(f"  Post {post_id}: {len(blog_prospects)} comments with URLs")
        for author, urls, comment_text in blog_prospects:
            for url in urls[:2]:
                if not url.startswith('http'): url = 'https://' + url
                for email in check_website_for_emails(url, timeout=8):
                    if email.lower() in seen_emails or check_db_duplicate(email): continue
                    fname, lname = extract_name_from_html(fetch_html(url, timeout=8))
                    if fname and lname:
                        seen_emails.add(email.lower())
                        all_prospects.append({
                            'first_name': fname, 'last_name': lname, 'email': email,
                            'hn_username': author, 'website_url': url, 'source_type': 'hn_comment_blog_url'
                        })
                        print(f"    {fname} {lname} | {email} | {url}")

    with open('/tmp/hn_blog_prospects.json', 'w') as f:
        json.dump(all_prospects, f, indent=2)
    print(f"\nTotal new prospects: {len(all_prospects)}")
    print(f"Results: /tmp/hn_blog_prospects.json")

if __name__ == '__main__':
    main()
