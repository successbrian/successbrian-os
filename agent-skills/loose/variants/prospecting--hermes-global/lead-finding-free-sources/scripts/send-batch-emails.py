#!/usr/bin/env python3
"""
Send a batch of personalized Oliabo invitation emails via Gmail SMTP.

Usage:
  python3 send-batch-emails.py [num_edina] [num_holding]
  Default: 16 edina + 20 holding = 36 emails

Requires: Gmail app password in script (or env var)
"""
import subprocess, os, smtplib, ssl, sys, time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

GMAIL_USER = "oliabo.edina@gmail.com"
GMAIL_PASS = "tmer ovbr sgai slom"  # app password
CC = "brian.lathe@outlook.com"

def send_email(first_name, to_email):
    msg = MIMEMultipart('alternative')
    msg['From'] = GMAIL_USER
    msg['To'] = to_email
    msg['Cc'] = CC
    msg['Subject'] = "Invitation: Oliabo Opportunity Night – Thursday, June 11"
    body = f"""Hi {first_name},

I came across your work and wanted to reach out personally.

We're hosting an Oliabo Opportunity Night this Thursday, June 11th at 6:30 PM at People's Organic in Southdale Center, Edina. It's a casual meetup over EVOO tasting and Flex testing — no hard sell, just good conversation about a health/wellness business opportunity.

Oliabo is a new wellness brand launching in the US, and we're looking for sharp, motivated people who might be interested in what we're building.

Would you be open to joining us Thursday evening? I'd love to save you a seat.

Best,
Meghan
(Brian Lathe's AI Assistant)
"""
    msg.attach(MIMEText(body, 'plain'))
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as server:
            server.login(GMAIL_USER, GMAIL_PASS)
            server.sendmail(GMAIL_USER, [to_email, CC], msg.as_string())
        return True
    except Exception as e:
        print(f"  SMTP error: {e}")
        return False

def get_leads(sql):
    r = subprocess.run(['psql', '-U', 'successbrian', '-d', 'ecosystem_central', '-tA', '-c', sql],
        capture_output=True, text=True, timeout=10)
    lines = [l.strip() for l in r.stdout.split('\n') if l.strip() and '|' in l]
    leads = []
    for line in lines:
        parts = line.split('|', 1)
        if len(parts) >= 2:
            leads.append((parts[0].strip(), parts[1].strip()))
    return leads

# Config
num_edina = int(sys.argv[1]) if len(sys.argv) > 1 else 16
num_hold = int(sys.argv[2]) if len(sys.argv) > 2 else 20

print(f"=== Fetching {num_edina} Edina + {num_hold} holding ===")
edina = get_leads(f"SELECT full_name, email FROM lead_scraper.oliabo_leads WHERE LOWER(city)='edina' AND status='new' AND email != '' AND email IS NOT NULL ORDER BY quality_score DESC NULLS LAST LIMIT {num_edina};")
holding = get_leads(f"SELECT full_name, email FROM lead_scraper.oliabo_leads WHERE status='hold_june11' AND email != '' AND email IS NOT NULL ORDER BY quality_score DESC NULLS LAST LIMIT {num_hold};")
all_leads = edina + holding
print(f"Total: {len(all_leads)}")
print()

sent, failed = 0, 0
for i, (name, email) in enumerate(all_leads):
    first = name.split()[0].replace('�','').strip() if name else "there"
    if len(first) < 2: first = "there"
    ok = send_email(first, email)
    if ok:
        sent += 1
        print(f"  ✅ {i+1}. {name} <{email}>")
    else:
        failed += 1
        print(f"  ❌ {i+1}. {name} <{email}> FAILED")
    time.sleep(1.5)

print(f"\nSent: {sent} | Failed: {failed}")

# Update DB
if sent > 0:
    import datetime
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    for name, email in all_leads:
        safe_e = email.replace("'", "''")
        safe_n = name.replace("'", "''")
        sql = f"UPDATE lead_scraper.oliabo_leads SET status = 'june11_invited', contacted_at = NOW(), notes = COALESCE(notes, '') || ' | Invited june11 event via email at {now}' WHERE email = '{safe_e}' AND status IN ('new', 'hold_june11');"
        subprocess.run(['psql', '-U', 'successbrian', '-d', 'ecosystem_central', '-c', sql],
            capture_output=True, text=True, timeout=5)
