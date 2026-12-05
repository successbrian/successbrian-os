#!/usr/bin/env python3
"""Delta-scrape the two proven Socrata government license registries (100% email rate):
1. NOLA STR licenses  — data.nola.gov/resource/2ei9-wqw2 (operator_email)
2. Oregon notaries    — data.oregon.gov/resource/m934-wp3t (email_address)

Both were fully drained on Aug 25 2026; re-runs return 0 net-new until the registries gain
new rows. Safe to run on any schedule — dedup guard: WHERE NOT EXISTS on email.
Sources: general-scout:nola-str / general-scout:or-notary.

Usage: python3 registry_delta_scrape.py
"""
import json
import ssl
import subprocess
import urllib.parse
import urllib.request

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "Mozilla/5.0"}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=25, context=ctx).read())


def existing_emails(where):
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
         "-d", "ecosystem_central", "-t", "-A", "-c",
         f"SELECT email FROM lead_scraper.oliabo_leads WHERE {where}"],
        capture_output=True, text=True, timeout=60)
    return {e.strip().lower() for e in r.stdout.strip().split("\n") if e.strip()}


def insert(name, email, source, source_url, notes):
    esc = lambda s: (s or "").replace("'", "''")
    sql = (
        "INSERT INTO lead_scraper.oliabo_leads "
        "(full_name, email, source, source_url, notes, created_at) "
        f"SELECT '{esc(name)}', '{esc(email)}', '{source}', '{esc(source_url)}', "
        f"'{esc(notes)}', now() "
        f"WHERE NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads WHERE email = '{esc(email)}');"
    )
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
         "-d", "ecosystem_central", "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=20)
    return "INSERT 0 1" in r.stdout


def nola():
    url = ("https://data.nola.gov/resource/2ei9-wqw2.json?"
           + urllib.parse.urlencode({
               "$limit": 1200,
               "$where": "operator_email is not null"}))
    rows = fetch(url)
    have = existing_emails("source LIKE '%nola%'")
    n = 0
    for row in rows:
        email = (row.get("operator_email") or "").strip()
        name = (row.get("owner") or row.get("operator") or "").strip()
        addr = (row.get("address") or "").strip()
        if email and "@" in email and email.lower() not in have:
            if insert(name, email, "general-scout:nola-str",
                      "https://data.nola.gov/resource/2ei9-wqw2",
                      f"New Orleans STR license: {addr}"):
                n += 1
                have.add(email.lower())
    return n, len(rows)


def oregon_notary():
    rows = fetch("https://data.oregon.gov/resource/m934-wp3t.json?$limit=200")
    have = existing_emails("source LIKE '%notary%'")
    n = 0
    for row in rows:
        email = (row.get("email_address") or "").strip()
        name = (row.get("name_as_shown_on_your_notary") or "").strip()
        city = (row.get("city") or "").strip()
        if email and "@" in email and email.lower() not in have:
            if insert(name, email, "general-scout:or-notary",
                      "https://data.oregon.gov/resource/m934-wp3t",
                      f"Oregon notary commission holder, {city}"):
                n += 1
                have.add(email.lower())
    return n, len(rows)


if __name__ == "__main__":
    n1, t1 = nola()
    print(f"NOLA STR: {n1} inserted ({t1} rows fetched)")
    n2, t2 = oregon_notary()
    print(f"Oregon notary: {n2} inserted ({t2} rows fetched)")
    print(f"TOTAL registry inserts: {n1 + n2}")
