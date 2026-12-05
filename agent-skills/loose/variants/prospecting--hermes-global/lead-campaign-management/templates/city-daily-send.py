#!/usr/bin/env python3
"""
Template: City-Specific Daily Send Engine
Fork this for each new Oliabo city scout.

What to customize:
  1. EVENT_DATE — the event date
  2. CITY_NAME — city display name
  3. SPEAKER — who's speaking
  4. EMAIL_FROM / GMAIL_PASS — city's Gmail credentials
  5. LOCATION_TARGETS — city-specific area names for scoring
  6. STATE_FILTER — state code (IL, GA, TN, etc.)
  7. SEND_FROM / SEND_TO — hours for send window
  8. EMAIL_TEMPLATE — the HTML email body
"""
import sys, os, json, time, smtplib, ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# === CONFIGURE THESE PER CITY ===
CITY_NAME = "Chicago"
EVENT_DATE = "2026-06-24"
EVENT_NAME = f"Oliabo Opportunity Night — {CITY_NAME}"
EVENT_TIME = "6:30 PM - 8:00 PM"
SPEAKER = "Joe Morton, COO of Oliabo"
EMAIL_FROM = ""  # Set via env or .env
GMAIL_PASS = ""  # Set via env or .env
REGISTRATION_LINK = "https://oliaboevents.com/chicago?ref=email"
STATE_FILTER = "IL"
SEND_START_HOUR = 6
SEND_END_HOUR = 13
DAILY_TARGET = 250

# Location targets for quality scoring (city names in this area)
LOCATION_TARGETS = ['chicago', 'naperville', 'aurora', 'joliet', 'rockford',
    'elgin', 'wheaton', 'arlington heights', 'schaumburg', 'evanston',
    'skokie', 'oak park', 'forest park', 'berwyn', 'cicero']

# Health keywords for scoring
HEALTH_KW = ['health', 'wellness', 'nutrition', 'fitness', 'yoga', 'organic',
    'holistic', 'natural', 'supplement', 'coach', 'trainer',
    'meditation', 'biohacking', 'vitamin', 'probiotic']
# === END CITY CONFIG ===

SEND_WINDOW_MINUTES = (SEND_END_HOUR - SEND_START_HOUR) * 60
PAUSE_SECONDS = SEND_WINDOW_MINUTES * 60 // DAILY_TARGET

def esc(val):
    return str(val).replace("'", "''")

# Import DB
sys.path.insert(0, os.path.expanduser('~/scraping-tools/utils'))
sys.path.insert(0, '/home/foxtrot4/scraping-tools/utils')
from db import query, query_val, insert

def send_email(to_email, to_name):
    """Send a curiosity-driven invitation. Customize this template."""
    if not EMAIL_FROM or not GMAIL_PASS:
        print("ERROR: Email credentials not configured")
        return False
    
    msg = MIMEMultipart('alternative')
    msg['From'] = EMAIL_FROM
    msg['To'] = to_email
    msg['Subject'] = f"You're invited: {EVENT_NAME} — {EVENT_DATE} with {SPEAKER}"
    
    # Text version
    text = f"""Hi {to_name},
You're invited to an exclusive evening in {CITY_NAME} with {SPEAKER}.
📅 {EVENT_DATE} 🕡 {EVENT_TIME} 📍 {CITY_NAME}
Click here to register: {REGISTRATION_LINK}
Best, The {CITY_NAME} Oliabo Team"""
    
    # HTML version
    html = f"""<html><body>
<p>Hi {to_name},</p>
<p>You're invited to an exclusive evening in {CITY_NAME} with <strong>{SPEAKER}</strong>.</p>
<p>📅 <strong>{EVENT_DATE}</strong><br>
🕡 <strong>{EVENT_TIME}</strong><br>
📍 <strong>{CITY_NAME}</strong></p>
<p style="text-align:center;margin:30px 0">
  <a href="{REGISTRATION_LINK}" style="background-color:#4CAF50;color:white;padding:15px 30px;text-decoration:none;border-radius:5px;font-size:18px">
    Register Now
  </a>
</p>
<p>Best,<br>The {CITY_NAME} Oliabo Team</p>
</body></html>"""
    
    msg.attach(MIMEText(text, 'plain'))
    msg.attach(MIMEText(html, 'html'))
    
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as server:
            server.login(EMAIL_FROM, GMAIL_PASS)
            server.sendmail(EMAIL_FROM, [to_email], msg.as_string())
        return True
    except Exception as e:
        print(f"  FAIL send: {e}", flush=True)
        return False

def score_leads(batch_size=500):
    """Score leads for this city."""
    rows = query(f"""
        SELECT id, full_name, location_city, location_state, inferred_state,
               notes, metadata, social_status, msv_status
        FROM lead_scraper.oliabo_leads
        WHERE (quality_score IS NULL OR quality_score = 0)
          AND status NOT IN ('deceased', 'bad')
          AND (location_state ILIKE '%{STATE_FILTER}%' OR inferred_state ILIKE '%{STATE_FILTER}%')
        LIMIT {batch_size};
    """)
    if not rows:
        print(f"No unscored {CITY_NAME} leads.")
        return 0
    
    scored = 0
    for row in rows:
        lid, name, lcity, lstate, inferred, notes, meta, social, msv = row
        score = 0
        city_lower = (lcity or '').lower()
        state_lower = (lstate or inferred or '').lower()
        
        if any(ca in city_lower for ca in LOCATION_TARGETS):
            score += 40
        elif state_lower in (STATE_FILTER.lower(),):
            score += 20
        elif city_lower:
            score += 5
        else:
            score -= 10
        
        n = (notes or '').lower()
        ms = str(meta or '').lower()
        kw_count = sum(1 for kw in HEALTH_KW if kw in n or kw in ms)
        if kw_count > 0:
            score += min(30, kw_count * 10)
        
        if social and social.lower() not in ('', 'none', 'unknown'):
            score += 10
        
        if msv in ('completed', 'enriched', 'verified'):
            score += 10
        
        score = min(100, max(0, score))
        try:
            insert(f"UPDATE lead_scraper.oliabo_leads SET quality_score = {score} WHERE id = {lid};")
            scored += 1
        except:
            pass
    
    print(f"Scored {scored} {CITY_NAME} leads", flush=True)
    return scored

def pick_leads(count=250):
    """Pick highest-scored leads for this city."""
    rows = query(f"""
        SELECT l.id, l.full_name, l.quality_score, l.source, l.location_city
        FROM lead_scraper.oliabo_leads l
        WHERE l.status NOT IN ('chicago_invited', 'deceased', 'bad')
          AND l.quality_score IS NOT NULL AND l.quality_score > 20
          AND l.source NOT IN ('facebook','website','craigslist','news_trigger','forum_intent','rss_feed')
          AND (l.location_city ILIKE ANY(ARRAY[{','.join(f"'{t}%'" for t in LOCATION_TARGETS)}]))
        ORDER BY l.quality_score DESC, l.discovered_at ASC
        LIMIT {count};
    """)
    leads = [{'id': r[0], 'full_name': r[1], 'score': r[2], 'source': r[3], 'city': r[4]} for r in rows]
    print(f"\nTop {CITY_NAME} leads ({len(leads)}):")
    for l in leads[:5]:
        print(f"  {l['score']:3d}  {l['full_name'][:30]:30s}")
    return leads

def send_batch(leads):
    """Send to selected leads."""
    global EMAIL_FROM, GMAIL_PASS
    EMAIL_FROM = os.environ.get(f'OLIABO_{CITY_NAME.upper()}_GMAIL', '')
    GMAIL_PASS = os.environ.get(f'OLIABO_{CITY_NAME.upper()}_GMAIL_PASSWORD', '')
    
    if not EMAIL_FROM or not GMAIL_PASS:
        print(f"ERROR: {CITY_NAME} Gmail not configured")
        return 0, []
    
    sent = 0
    failed = []
    for i, lead in enumerate(leads):
        erows = query(f"SELECT email FROM lead_scraper.lead_emails WHERE lead_id = {lead['id']} LIMIT 1")
        to_email = erows[0][0] if erows else None
        if not to_email:
            failed.append(lead['full_name'])
            continue
        
        if send_email(to_email, lead['full_name'].split(' ')[0]):
            sent += 1
            insert(f"UPDATE lead_scraper.oliabo_leads SET status = '{CITY_NAME.lower()}_invited', contacted_at = NOW() WHERE id = {lead['id']};")
        
        if i < len(leads) - 1:
            time.sleep(PAUSE_SECONDS)
        if (i + 1) % 50 == 0:
            print(f"  {i+1}/{len(leads)} sent ({sent} ok)", flush=True)
    
    print(f"\nDone: {sent} sent, {len(failed)} failed")
    return sent, failed

def run():
    print(f"=== {CITY_NAME} Daily Send ({datetime.now():%Y-%m-%d}) ===")
    score_leads(500)
    leads = pick_leads(DAILY_TARGET)
    if leads:
        send_batch(leads)
    
    total = query_val(f"SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE status = '{CITY_NAME.lower()}_invited'")
    print(f"Total invited: {total} | Target: 3,000")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "score": score_leads(int(sys.argv[2]) if len(sys.argv) > 2 else 500)
        elif cmd == "pick": pick_leads(int(sys.argv[2]) if len(sys.argv) > 2 else 10)
        elif cmd == "send": run()
    else:
        print("Commands: score [n], pick [n], send")
