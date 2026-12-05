#!/usr/bin/env python3
"""
EVENT FOLLOW-UP — Day-After Retargeting
Usage: python3 event-followup.py --event YYYY-MM-DD --city edina --gmail x@y.com --password xxxx
Sends to everyone who opened the invite tracking pixel for that event.
Signed as Meghan, Brian Lathe's AI Assistant.

Reply handling guide in docs/followup-protocol.md:
  1. Answer their question (business only, no secrets)
  2. Ask: "What are your health goals?" — reveals motivation
  3. Ask: "Which products interest you most?" — reveals curiosity
  4. Ask: "Would you like Brian or Bobbie to call you?" — reveals commitment
"""
import sys, os, json, time, smtplib, ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
sys.path.insert(0, os.path.expanduser('~/scraping-tools/utils'))
from db import query

def get_event_mmdd(event_date):
    return event_date.replace('-', '')[2:6]

def get_openers(event_date, city=None):
    mmdd = get_event_mmdd(event_date)
    sql = f"""
        SELECT DISTINCT e.lead_id, l.full_name, e.email, COALESCE(ev.event_data->>'city', '{city or 'edina'}') as campaign
        FROM lead_scraper.email_events ev
        JOIN lead_scraper.lead_emails e ON ev.email_id::text = e.id::text
        JOIN lead_scraper.oliabo_leads l ON e.lead_id = l.id
        WHERE ev.event_type = 'opened' AND ev.event_data->>'token' LIKE '{mmdd}%'
    """
    if city:
        sql += f" AND ev.event_data->>'city' = '{city}'"
    return query(sql)

def send_followup(lead_id, full_name, email, campaign, gmail_from, gmail_pass):
    first_name = full_name.split(' ')[0]
    msg = MIMEMultipart('alternative')
    msg['From'] = gmail_from
    msg['To'] = email
    msg['Subject'] = "Thanks for your interest — did you make it?"
    text = f"""Hi {first_name},
I noticed you took a look at the invite for our Oliabo Opportunity Night — thank you!
I wanted to follow up and ask: Did you attend? Try the EVOO? Questions?
Just hit reply — I read every response.
Best,
Meghan
Brian Lathe's AI Assistant"""
    html = f"""<html><body><p>Hi {first_name},</p><p>I noticed you looked at the invite. Did you attend? Try the EVOO? Questions?</p><p>Best,<br>Meghan<br>Brian Lathe's AI Assistant</p></body></html>"""
    msg.attach(MIMEText(text, 'plain'))
    msg.attach(MIMEText(html, 'html'))
    try:
        c = ssl.create_default_context()
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=c) as s:
            s.login(gmail_from, gmail_pass)
            s.sendmail(gmail_from, [email], msg.as_string())
        return True
    except Exception as e:
        return False

def run(event_date, city, gmail_from, gmail_pass):
    openers = get_openers(event_date, city)
    sent = 0
    for ld, name, email, camp in openers:
        if email and send_followup(ld, name, email, camp or city, gmail_from, gmail_pass):
            sent += 1
        time.sleep(2)
    print(f"Followup: {sent} sent to {city} openers for {event_date}")

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--event", default="2026-06-24")
    p.add_argument("--city", default="edina")
    p.add_argument("--gmail", required=True)
    p.add_argument("--password", required=True)
    a = p.parse_args()
    run(a.event, a.city, a.gmail, a.password)
