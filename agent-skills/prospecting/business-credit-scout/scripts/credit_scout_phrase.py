#!/usr/bin/env python3
"""Business Credit Scout — phrase-search pass (highest-yield HN method).

Reuses v3 hardening (brand/junk/TLD filters, name extraction, email validation,
per-email dedup) but swaps the intent-query list for the proven email-phrase
search across recent HN comments (search_by_date, 7-day window), which
consistently yields 4-8 real leads/cycle vs 0 for intent queries.
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from credit_scout_v3 import (hf, pg, valid_email, valid_person_name, name_from_about,
                             name_from_email_local, pick_email, EMAIL_RE, HTML_TAG,
                             insert, load_existing)

PHRASES = [
    "my email is",
    "reach me at",
    "email me at",
    "contact me at",
    "ping me at",
    "shoot me an email",
    "drop me a line",
    "happy to chat",
]

# Recent window: last 7 days (seconds since epoch)
import urllib.parse
NOW = int(time.time())
WINDOW = NOW - 7 * 86400

def main():
    existing = load_existing()
    print(f"[*] existing emails loaded: {len(existing)}")
    seen_authors = {}
    total_hits = 0
    for phrase in PHRASES:
        url = ("https://hn.algolia.com/api/v1/search_by_date?query="
               + urllib.parse.quote(phrase)
               + f"&tags=comment&hitsPerPage=100&numericFilters=created_at_i>{WINDOW}")
        try:
            data = hf(url)
        except Exception as e:
            print(f"[!] phrase fail {phrase!r}: {e}")
            continue
        hits = data.get('hits', [])
        total_hits += len(hits)
        for hit in hits:
            author = hit.get('author')
            if not author:
                continue
            text = (hit.get('comment_text') or '') + ' ' + (hit.get('story_text') or '')
            c_emails = [e for e in EMAIL_RE.findall(text) if valid_email(e)]
            if author not in seen_authors:
                seen_authors[author] = {'ctx': text[:200], 'c_emails': c_emails, 'phrase': phrase}
            else:
                seen_authors[author]['c_emails'] += c_emails
                seen_authors[author]['ctx'] = seen_authors[author]['ctx'] or text[:200]
        time.sleep(0.15)
    print(f"[*] total comment hits: {total_hits}; unique authors: {len(seen_authors)}")

    inserted = []
    skipped = 0
    for author, info in seen_authors.items():
        try:
            prof = hf(f'https://hacker-news.firebaseio.com/v0/user/{author}.json')
        except Exception:
            skipped += 1
            continue
        about = (prof or {}).get('about') or ''
        email = pick_email(about, info.get('c_emails', []))
        if not email or email in existing:
            skipped += 1
            continue
        name = name_from_about(about) or name_from_email_local(email)
        if not name:
            skipped += 1
            continue
        first, last = name
        pid, status = insert(first, last, email, info.get('phrase', ''))
        if pid:
            inserted.append((pid, first, last, email, info.get('phrase', '')))
            print(f"  + {first} {last} <{email}> id={pid} [{info.get('phrase','')}]")
        else:
            skipped += 1
        time.sleep(0.05)

    print(f"\n==== RESULT ====\nInserted: {len(inserted)} | Skipped: {skipped}")
    for pid, first, last, email, phrase in inserted:
        print(f"  {pid}\t{first} {last}\t{email}\t[{phrase}]")

if __name__ == '__main__':
    main()
