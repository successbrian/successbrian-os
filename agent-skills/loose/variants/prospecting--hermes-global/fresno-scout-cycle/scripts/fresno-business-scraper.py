#!/usr/bin/env python3
"""
Fresno Business Directory Scraper
Extracts health/wellness business contacts from Fresno-area business directories.
Returns names with emails when available.
"""
import subprocess
import re
import time
import urllib.request

def curl_text(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read().decode()
    except:
        return ""

def pg_insert(sql):
    cmd = ["psql", "-U", "successbrian", "-d", "ecosystem_central", "-c", sql]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    return r.returncode == 0

# WhoDoYou Fresno nutritionists
html = curl_text("https://www.whodoyou.com/l/fresno-ca/nutritionist")
emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', html)
names = re.findall(r'[A-Z][a-z]+ [A-Z][a-z]+', html)

for name in names[:10]:
    # Check for known role-based names to skip
    if any(skip in name.lower() for skip in ['recommended', 'find', 'search', 'home']):
        continue
    pg_insert(f"INSERT INTO lead_scraper.oliabo_leads (city, full_name, email, phone, source, notes, status, quality_score) VALUES ('Fresno', '{name}', '', '', 'fresno_directory', 'WhoDoYou nutritionist', 'suspect', 40) ON CONFLICT DO NOTHING;")

print(f"Fresno directory extraction complete: {len(names)} names checked")