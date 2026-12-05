#!/usr/bin/env python3
"""intently.co batch scraper — Got Backup CA metro lead harvest.

Run instead of hand-typing a curl per city/category. Fetches each supplier
listing page, splits cards, extracts email/phone/domain/title, and prints JSON
candidates that carry an email.

Usage:
  python3 intently-scrape.py "Sacramento/Massage+Therapy" "Fresno/Chiropractor" ...

Each arg is "City/Category" (spaces already +-encoded, e.g. "Santa+Ana/Chiropractor",
"Reflexology+Services"). Category slugs are case-sensitive — see
intently-co-ca-pipeline.md for the exact list.

This script only emits RAW candidates. Grading (A/B/C/X), location-check
(area code + title must be CA), name-enrichment, and dedup against deployed
lines happen in the cycle workflow — NOT here. See intently-co-ca-pipeline.md.

Proven Cycle #458 (2026-08-17): 23 pages → 24 fresh Grade A/B candidates in
one pass; Santa Rosa + Walnut Creek returned 0 cards (dead ends).
"""
import subprocess, re, sys, time, json

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
BASE = "https://intently.co/suppliers/United+States"
SLEEP = 0.6  # polite delay between requests


def fetch(url):
    try:
        r = subprocess.run(["curl", "-s", "-m", "25", "-A", UA, url],
                           capture_output=True, text=True, timeout=30)
        return r.stdout
    except Exception:
        return ""


def parse_cards(html):
    # Split on the card marker ONLY — NOT on 'class="pin' (pin__front/pin__back
    # would false-split). This is the #1 parsing pitfall.
    cards = re.split(r'<div class="pin effect__click"', html)
    out = []
    for c in cards[1:]:
        email = phone = domain = title = None
        m = re.search(r'mailto:([^"\'\?]+)', c)
        if m:
            email = m.group(1).strip()
        m = re.search(r'tel:([^"\'\?]+)', c)
        if m:
            phone = m.group(1).strip()
        m = re.search(r'word-break:break-all;?"?>\s*([^<]+?)\s*</div>', c)
        if m:
            domain = m.group(1).strip()
        m = re.search(r'rel="nofollow"[^>]*>([^<]+)</a>', c)
        if m:
            title = m.group(1).strip()
        out.append({"email": email, "phone": phone, "domain": domain, "title": title})
    return out


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    for arg in sys.argv[1:]:
        if "/" not in arg:
            print(f"SKIP (need City/Category): {arg}", file=sys.stderr)
            continue
        city, cat = arg.split("/", 1)
        url = f"{BASE}/{city}/{cat}"
        cards = parse_cards(fetch(url))
        n = len(cards)
        emails = sum(1 for c in cards if c["email"])
        print(f"\n===== {city} / {cat} — {n} cards, {emails} with email =====")
        for c in cards:
            if c["email"]:
                print(json.dumps(c, ensure_ascii=False))
        time.sleep(SLEEP)


if __name__ == "__main__":
    main()
