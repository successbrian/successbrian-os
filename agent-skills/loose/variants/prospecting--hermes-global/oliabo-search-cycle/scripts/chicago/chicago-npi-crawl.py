#!/usr/bin/env python3
"""
Chicago NPI Registry API crawl — 42 metro cities × 12 taxonomy categories.

Fetches healthcare providers (chiropractors, nutritionists, acupuncturists,
massage therapists, physical therapists, nurse practitioners, dietitians,
social workers, psychologists, physicians, occupational therapists, midwives)
from the free, unauthenticated NPI Registry API.

Output: /tmp/chicago-npi-results.json (array of provider dicts)

Usage:
  python3 scripts/chicago/chicago-npi-crawl.py

Proven: 504 API calls → 26,918 raw → 23,775 deduped providers (Jul 12, 2026)
"""
import urllib.request, urllib.parse, json, time, sys
from collections import Counter

# ── 42 proven Chicago metro cities ──
CITIES = [
    "chicago", "evanston", "oak park", "skokie", "arlington heights",
    "naperville", "aurora", "joliet", "schaumburg", "palatine",
    "hoffman estates", "elgin", "highland park", "deerfield",
    "northbrook", "glenview", "park ridge", "oak lawn", "orland park",
    "downers grove", "lombard", "elmhurst", "cicero", "berwyn",
    "brookfield", "la grange", "hinsdale", "clarendon hills",
    "bolingbrook", "plainfield", "st charles", "geneva", "batavia",
    "crystal lake", "libertyville", "vernon hills", "buffalo grove",
    "wheeling", "mount prospect", "des plaines", "niles", "morton grove"
]

TAXONOMIES = [
    ("chiropractor", "Chiropractor"),
    ("nutritionist", "Nutritionist/Dietitian"),
    ("acupuncturist", "Acupuncturist"),
    ("massage therapist", "Massage Therapist"),
    ("physical therapist", "Physical Therapist"),
    ("nurse practitioner", "Nurse Practitioner"),
    ("dietitian", "Dietitian/Nutritionist"),
    ("social worker", "Social Worker"),
    ("psychologist", "Psychologist"),
    ("physician", "Physician"),
    ("occupational therapist", "Occupational Therapist"),
    ("midwife", "Midwife"),
]


def fetch_npi(city, tax_desc):
    """Fetch providers from NPI API for a city + taxonomy. Returns list."""
    params = [
        ("version", "2.1"), ("state", "IL"), ("city", city.lower()),
        ("taxonomy_description", tax_desc), ("limit", "200")
    ]
    url = "https://npiregistry.cms.hhs.gov/api/?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read().decode())
        return data.get("results", [])
    except Exception as e:
        print(f"  ERROR {city}/{tax_desc}: {e}", file=sys.stderr)
        return []


def main():
    all_providers = []
    total_calls = 0

    for city in CITIES:
        for tax_slug, tax_label in TAXONOMIES:
            results = fetch_npi(city, tax_slug)
            total_calls += 1
            for p in results:
                basic = p.get("basic", {})
                fn = (basic.get("first_name") or "").strip()
                ln = (basic.get("last_name") or "").strip()
                if not fn or not ln:
                    continue
                taxonomies = p.get("taxonomies", [{}])
                tax = (taxonomies[0].get("desc") or tax_label) if taxonomies else tax_label
                # Get LOCATION address (preferred)
                phone = ""
                addr_city = city.title()
                addr_state = "IL"
                for addr in p.get("addresses", []):
                    if addr.get("address_purpose") == "LOCATION":
                        phone = addr.get("telephone_number", "")
                        addr_city = addr.get("city", city).title()
                        addr_state = addr.get("state", "IL")
                        break
                all_providers.append({
                    "fn": fn, "ln": ln, "city": addr_city, "state": addr_state,
                    "tax": tax, "phone": phone, "npi": p.get("number", ""),
                    "search_city": city.title()
                })
            time.sleep(0.3)  # ~3 req/s = well within rate limits

    print(f"API calls: {total_calls}", file=sys.stderr)
    print(f"Raw providers: {len(all_providers)}", file=sys.stderr)

    # Dedup by (first_name, last_name, city)
    seen = set()
    deduped = []
    for p in all_providers:
        key = (p["fn"].lower(), p["ln"].lower(), p["city"].lower())
        if key not in seen:
            seen.add(key)
            deduped.append(p)

    print(f"After dedup: {len(deduped)}", file=sys.stderr)

    with open("/tmp/chicago-npi-results.json", "w") as f:
        json.dump(deduped, f)
    print(f"Written to /tmp/chicago-npi-results.json", file=sys.stderr)

    # Summary
    city_counts = Counter(p["city"] for p in deduped)
    print("\n--- Top Cities ---", file=sys.stderr)
    for city, count in city_counts.most_common(15):
        print(f"  {city}: {count}", file=sys.stderr)

    tax_counts = Counter(p["tax"] for p in deduped)
    print("\n--- Top Taxonomies ---", file=sys.stderr)
    for tax, count in tax_counts.most_common(15):
        print(f"  {tax}: {count}", file=sys.stderr)

    return deduped


if __name__ == "__main__":
    main()
