#!/usr/bin/env python3
"""
Phone-Based Outreach Report for Fresno Metro
When email coverage is low (<5%), use phone-verified leads for call outreach.
This script generates call-ready lead lists from ecosystem_central.
"""
import subprocess
import json
from datetime import datetime

DB = "ecosystem_central"

def pg_query(sql):
    cmd = ['psql', '-U', 'successbrian', '-d', DB, '-t', '-A', '-c', sql]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return r.stdout.strip() if r.returncode == 0 else None

print("FRESCO METRO PHONE-ONLY OUTREACH REPORT")
print(f"Generated: {datetime.now().isoformat()}")
print("=" * 60)

# Identify Fresno metro area phone prefixes
fresno_prefixes = ['559-', '209-']

# Get call-ready leads (phone verified, Fresno metro)
sql = """
SELECT full_name, phone, city, source, quality_score
FROM lead_scraper.oliabo_leads 
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND phone IS NOT NULL AND phone != ''
AND (phone LIKE '559%' OR phone LIKE '209%')
ORDER BY quality_score DESC
LIMIT 100;
"""
result = pg_query(sql)
print("\nTOP 100 CALL-READY LEADS:")
print(result)

# Summary stats
summary_sql = """
SELECT 
    COUNT(*) as total_phone_leads,
    COUNT(*) FILTER (WHERE quality_score >= 50) as high_score,
    COUNT(*) FILTER (WHERE source LIKE 'npi%') as npi_based
FROM lead_scraper.oliabo_leads 
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND phone IS NOT NULL AND phone != ''
AND (phone LIKE '559%' OR phone LIKE '209%');
"""
result = pg_query(summary_sql)
print(f"\nSUMMARY: {result}")

# Generate call script recommendation
print("\n" + "=" * 60)
print("CALL SCRIPT TEMPLATE:")
print("""
Hello, this is [Your Name] calling about Dream Big Fresno - a wellness networking 
event on Saturday, August 15th featuring Joe Morton, our COO. 

We're connecting with health and wellness professionals in the Fresno area. Would 
you be interested in attending or learning more about opportunities in network 
marketing and wellness consulting?

[If yes:] Great! I can text you the details to [phone]. What's the best 
email to send information?

[If no:] No problem - is there anyone in your network who might be interested?
""")

# Write to reports table
report = {
    "generated": datetime.now().isoformat(),
    "type": "phone_outreach_report",
    "total_call_ready": int((pg_query("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford') AND phone IS NOT NULL AND phone != ''") or 0)),
    "high_score_call_ready": int((pg_query("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford') AND phone IS NOT NULL AND phone != '' AND quality_score >= 50") or 0))
}

report_sql = f"INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary, details) VALUES ('oliabo-nashville', 'phone_outreach_report', 'Fresno metro call-ready leads: {report[\"total_call_ready\"]} total, {report[\"high_score_call_ready\"]} high-score', '{json.dumps(report).replace(chr(39), chr(39)+chr(39))}'::jsonb);"
subprocess.run(['psql', '-U', 'successbrian', '-d', DB, '-c', report_sql], capture_output=True)