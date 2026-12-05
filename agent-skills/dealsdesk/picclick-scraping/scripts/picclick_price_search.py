#!/usr/bin/env python3
"""PicClick search -> title+price pairs. Verified working Sep 2026.

Usage:
    python3 picclick_price_search.py "32GB DDR4 2666 UDIMM"
    python3 picclick_price_search.py "HP ProDesk 400 G7 i5-10500"

Gotcha this solves: the naive grep for itemprop="price" or $X.XX returns
PRICES WITHOUT TITLES (or nothing at all), so you can't tell a $60 8GB lot
from a $250 64GB kit. The reliable pattern is:
  anchor href ending in -<9+ digit itemid>.html  ->  next $X.XX after the anchor
Search pages return 200 without any cookie; only DETAIL pages need the
lasturl cookie (see SKILL.md).
"""
import re
import sys
import urllib.request
import urllib.parse

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124 Safari/537.36"}


def search(query):
    url = "https://picclick.com/?q=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="ignore")


def parse(html, limit=30):
    items = []
    for m in re.finditer(
        r'href="(/(?:[^"/]+/)*[^"]*?[A-Za-z0-9_-]+-(\d{9,})\.html)"[^>]*>(.*?)</a>',
        html, re.DOTALL,
    ):
        _url, _itemid, inner = m.groups()
        title = re.sub(r"<[^>]+>", " ", inner)
        title = re.sub(r"\s+", " ", title).strip()
        after = html[m.end():m.end() + 600]
        pm = re.search(r"\$([0-9,]+\.\d{2})", after)
        price = float(pm.group(1).replace(",", "")) if pm else None
        if title and price:
            items.append((price, title[:90]))
            if len(items) >= limit:
                break
    return items


if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else "32GB DDR4 2666 UDIMM"
    got = parse(search(q))
    if not got:
        print("No listings parsed.")
        sys.exit(1)
    for p, t in got:
        print(f"${p:7.2f}  {t}")
