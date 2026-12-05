#!/usr/bin/env python3
"""Business Credit Scout — fresh-pass (cron, Aug 13 2026).

Pool saturated: sweep got 0/1676. This pass uses:
  1. Fresh business-credit intent queries (Aug 26 list) across comment/ask_hn/story.
  2. Dev.to article scan (business/funding tags) with website email scrape.

Reuses hardened v3 helpers (quality filters + insert).
"""
import sys, os, time, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from credit_scout_v3 import (hf, pg, valid_email, valid_person_name, name_from_about,
                             name_from_email_local, pick_email, EMAIL_RE, HTML_TAG,
                             insert, load_existing)
import urllib.parse, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (compatible; business-credit-scout/3.1)'}

# Placeholder/template local-parts that are never a real person's address.
# Exempt when the domain itself contains the author's first+last name
# (e.g. me@sanjayshankar.me — the "me@" personal-domain pattern).
PLACEHOLDER_LOCAL = {'you', 'your', 'me', 'my', 'test', 'example', 'sample',
                     'ornek', 'isletmeniz', 'beispiel', 'ejemplo', 'exemple',
                     'mail', 'email', 'info', 'contact', 'placeholder',
                     'username', 'user', 'name', 'emailaddress', 'mailto'}

def valid_personal_email(email, surname=None):
    """valid_email + placeholder local-part guard.

    Placeholder/template local-parts (you@, ornek@, beispiel@, example@, ...)
    are rejected by default. The me@/mail@ personal-domain pattern is exempt
    ONLY when a surname is supplied and the domain carries it
    (e.g. me@sanjayshankar.me with surname="shankar").
    """
    if not valid_email(email):
        return False
    local_l = email.split('@')[0].lower().split('+')[0]
    if local_l in PLACEHOLDER_LOCAL:
        if surname and surname.lower() in email.split('@')[1].lower():
            return True
        return False
    return True

FRESH_QUERIES = [
    "business credit card startup", "startup funding 2026", "merchant cash advance",
    "working capital loan small business", "equipment financing business",
    "invoice factoring business", "business credit building", "minority business funding",
    "veteran business loan", "self employed business funding", "entrepreneur financing options",
    "business funding gap", "startup line of credit", "corporate credit building startup",
    "new LLC business funding", "small business grant funding", "business expansion funding",
    "freelancer business credit", "revenue based financing startup", "business loan for startup",
    "small business credit line", "new business funding options", "entrepreneur loan application",
    "startup capital raise 2026", "business credit card for new business", "how to fund a small business",
    "business financing for llc", "working capital for startup", "micro business loan",
    "side business funding", "business grant for startup", "bootstrapped business funding",
    "founder business credit", "sole proprietor business loan", "SBA loan small business",
    "business credit score building", "fund my business idea", "looking for business investor",
    "business expansion capital", "business funding entrepreneur", "business credit card application",
    "I need a business loan", "how do I get funding for my business", "looking for angel investor",
    "seeking seed funding", "DUNS number business credit", "vendor credit for new business",
    "business credit without personal guarantee", "net 30 account business", "NAV business credit",
    "paydex score",
]

def hn_intent_pass(existing):
    seen = {}
    for q in FRESH_QUERIES:
        for tag in ['comment', 'ask_hn', 'story']:
            url = ("https://hn.algolia.com/api/v1/search?query=" + urllib.parse.quote(q)
                   + f"&tags={tag}&hitsPerPage=10&numericFilters=created_at_i>1672531200")
            try:
                data = hf(url)
            except Exception as e:
                print(f"[!] hn fail {q}/{tag}: {e}")
                continue
            for hit in data.get('hits', []):
                author = hit.get('author')
                if not author:
                    continue
                text = (hit.get('comment_text') or '') + ' ' + (hit.get('story_text') or '')
                c_emails = [e for e in EMAIL_RE.findall(text) if valid_email(e)]
                if author not in seen:
                    seen[author] = {'ctx': text[:200], 'c_emails': c_emails, 'q': q}
                else:
                    seen[author]['c_emails'] += c_emails
            time.sleep(0.1)
    print(f"[*] hn intent: {len(seen)} unique authors")
    return seen

def scrape_email(url):
    """Fetch a page and return first valid personal email found."""
    if not url:
        return None
    if not url.startswith('http'):
        url = 'https://' + url
    try:
        req = urllib.request.Request(url, headers=UA)
        html = urllib.request.urlopen(req, timeout=10).read().decode('utf-8', 'ignore')
    except Exception:
        return None
    for e in EMAIL_RE.findall(html):
        if valid_personal_email(e):
            return e
    return None

def devto_pass(existing):
    tags = ['business', 'startup', 'funding', 'finance', 'entrepreneurship',
            'smallbusiness', 'freelancing', 'fintech']
    seen = {}
    for tag in tags:
        for sort in ['fresh']:
            url = f"https://dev.to/api/articles?tag={tag}&per_page=20&state={sort}"
            try:
                req = urllib.request.Request(url, headers=UA)
                arts = json.loads(urllib.request.urlopen(req, timeout=15).read())
            except Exception as e:
                print(f"[!] devto fail {tag}: {e}")
                continue
            for a in arts:
                u = a.get('user') or {}
                uid = u.get('user_id')
                if not uid or uid in seen:
                    continue
                seen[uid] = u
            time.sleep(0.2)
    print(f"[*] devto: {len(seen)} unique authors")
    return list(seen.values())

def main():
    existing = load_existing()
    print(f"[*] existing emails: {len(existing)}")

    # --- HN intent pass ---
    authors = hn_intent_pass(existing)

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
        pid, status = insert(first, last, email, info.get('q', ''))
        if pid:
            inserted.append((pid, first, last, email, 'hn:' + info.get('q', '')))
            print(f"  + HN {first} {last} <{email}> id={pid} [{info.get('q','')}]")
        else:
            skipped += 1
        time.sleep(0.05)

    # --- Dev.to pass ---
    dev_users = devto_pass(existing)
    for u in dev_users:
        name = (u.get('name') or '').strip()
        gh = u.get('github_username')
        site = u.get('website_url')
        # brand filter
        low = name.lower()
        if not name or len(name.split()) < 2:
            skipped += 1
            continue
        if any(w in low for w in ['inc','ltd','llc','corp','studio','agency','team','group',
            'solutions','digital','official','app','news','magazine','capital','partners',
            'fund','searchrush','plus','lab','hub','network','cloud','tech','ai','data']):
            skipped += 1
            continue
        parts = name.split()
        first, last = parts[0], parts[-1]
        if not valid_person_name(first, last):
            skipped += 1
            continue
        email = scrape_email(site)
        if not email or email in existing:
            # try github
            if gh:
                try:
                    req = urllib.request.Request(f'https://api.github.com/users/{gh}',
                        headers={**UA, 'Accept': 'application/vnd.github+json'})
                    gprof = json.loads(urllib.request.urlopen(req, timeout=8).read())
                    email = gprof.get('email')
                except Exception:
                    email = None
        if not email or email in existing:
            skipped += 1
            continue
        if not valid_personal_email(email, surname=last):
            skipped += 1
            continue
        pid, status = insert(first, last, email, 'devto')
        if pid:
            inserted.append((pid, first, last, email, 'devto'))
            print(f"  + DEV {first} {last} <{email}> id={pid}")
        else:
            skipped += 1
        time.sleep(0.1)

    print(f"\n==== RESULT ====\nInserted: {len(inserted)} | Skipped: {skipped}")
    for pid, first, last, email, src in inserted:
        print(f"  {pid}\t{first} {last}\t{email}\t[{src}]")

if __name__ == '__main__':
    main()
