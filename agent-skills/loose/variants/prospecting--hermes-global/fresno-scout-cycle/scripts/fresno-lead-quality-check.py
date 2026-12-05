#!/usr/bin/env python3
"""
Quick Fresno Lead Quality Check
Run this before any outreach to verify data quality
"""
import subprocess

def run_query(sql):
    cmd = ['psql', '-U', 'successbrian', '-d', 'ecosystem_central', '-t', '-A', '-c', sql]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    return r.stdout.strip() if r.returncode == 0 else "ERROR"

print("FRESCO LEAD QUALITY CHECK - QUICK VERIFICATION")
print("=" * 60)

# Total leads
total = run_query("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford');")
print(f"Total Fresno metro leads: {total}")

# Genuine emails
emails = run_query("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford') AND email IS NOT NULL AND email != '' AND email ~ '@[a-zA-Z0-9]';")
print(f"Genuine emails: {emails}")

# Phone-verified
phones = run_query("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford') AND phone IS NOT NULL AND phone != '';")
print(f"Phone-verified: {phones}")

# High-score with phones
high_score = run_query("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford') AND quality_score >= 50 AND phone IS NOT NULL AND phone != '';")
print(f"High-score (≥50) with phones: {high_score}")

# NPI providers
npi = run_query("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE source = 'npi_fresno_metro';")
print(f"NPI healthcare providers: {npi}")

# Outreach recommendation
email_pct = (int(emails) / int(total) * 100) if int(total) > 0 else 0
if email_pct < 5:
    print(f"\nRECOMMENDATION: Phone-based outreach primary ({email_pct:.1f}% email coverage)")
else:
    print(f"\nRECOMMENDATION: Email outreach viable ({email_pct:.1f}% email coverage)")