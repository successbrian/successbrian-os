#!/usr/bin/env python3
"""Business Credit Scout — expanded sweep (cron #3, Aug 13).

Combines three proven-yield methods, reusing v3 hardening:
  1. Email-phrase search (RELEVANCE sort, wide window) — top matches.
  2. Email-phrase search (RECENCY sort, 30-day window) — fresh matches.
  3. "Who wants to be hired" / SEEKING WORK thread comments.
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from credit_scout_v3 import (hf, pg, valid_email, valid_person_name, name_from_about,
                             name_from_email_local, pick_email, EMAIL_RE, HTML_TAG,
                             insert, load_existing)
import urllib.parse

PHRASES = [
    "my email is", "reach me at", "email me at", "contact me at",
    "ping me at", "shoot me an email", "drop me a line", "happy to chat",
    "reach out to me", "message me at", "DM me", "email in profile",
]

NOW = int(time.time())
WIDE = 1700000000          # Nov 2023
RECENT = NOW - 30 * 86400  # last 30 days

def sweep(endpoint, phrases, window, hits_per_page, label):
    seen = {}
    total = 0
    for phrase in phrases:
        url = (f"https://hn.algolia.com/api/v1/{endpoint}?query="
               + urllib.parse.quote(phrase)
               + f"&tags=comment&hitsPerPage={hits_per_page}&numericFilters=created_at_i>{window}")
        try:
            data = hf(url)
        except Exception as e:
            print(f"[!] {label} phrase fail {phrase!r}: {e}")
            continue
        hits = data.get('hits', [])
        total += len(hits)
        for hit in hits:
            author = hit.get('author')
            if not author:
                continue
            text = (hit.get('comment_text') or '') + ' ' + (hit.get('story_text') or '')
            c_emails = [e for e in EMAIL_RE.findall(text) if valid_email(e)]
            if author not in seen:
                seen[author] = {'ctx': text[:200], 'c_emails': c_emails, 'phrase': phrase, 'label': label}
            else:
                seen[author]['c_emails'] += c_emails
                seen[author]['ctx'] = seen[author]['ctx'] or text[:200]
        time.sleep(0.12)
    print(f"[*] {label}: {total} hits, {len(seen)} unique authors")
    return seen

def hired_sweep():
    seen = {}
    total = 0
    for q in ["who wants to be hired", "SEEKING WORK", "ask hn who is hiring freelance"]:
        url = ("https://hn.algolia.com/api/v1/search?query=" + urllib.parse.quote(q)
               + "&tags=comment&hitsPerPage=100&numericFilters=created_at_i>1700000000")
        try:
            data = hf(url)
        except Exception as e:
            print(f"[!] hired sweep fail {q!r}: {e}")
            continue
        hits = data.get('hits', [])
        total += len(hits)
        for hit in hits:
            author = hit.get('author')
            if not author:
                continue
            text = (hit.get('comment_text') or '') + ' ' + (hit.get('story_text') or '')
            c_emails = [e for e in EMAIL_RE.findall(text) if valid_email(e)]
            if author not in seen:
                seen[author] = {'ctx': text[:200], 'c_emails': c_emails, 'phrase': q, 'label': 'hired'}
            else:
                seen[author]['c_emails'] += c_emails
        time.sleep(0.12)
    print(f"[*] hired: {total} hits, {len(seen)} unique authors")
    return seen

def main():
    existing = load_existing()
    print(f"[*] existing emails loaded: {len(existing)}")

    authors = {}
    for d in sweep('search', PHRASES, WIDE, 100, 'relevance').items():
        authors.setdefault(d[0], d[1])
    for d in sweep('search_by_date', PHRASES, RECENT, 100, 'recency').items():
        authors.setdefault(d[0], d[1])
    for d in hired_sweep().items():
        authors.setdefault(d[0], d[1])

    print(f"[*] total unique authors: {len(authors)}")

    inserted = []
    skipped = 0
    for author, info in authors.items():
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
            inserted.append((pid, first, last, email, info.get('phrase', ''), info.get('label','')))
            print(f"  + {first} {last} <{email}> id={pid} [{info.get('label','')}/{info.get('phrase','')}]")
        else:
            skipped += 1
        time.sleep(0.05)

    print(f"\n==== RESULT ====\nInserted: {len(inserted)} | Skipped: {skipped}")
    for pid, first, last, email, phrase, label in inserted:
        print(f"  {pid}\t{first} {last}\t{email}\t[{label}/{phrase}]")

if __name__ == '__main__':
    main()
