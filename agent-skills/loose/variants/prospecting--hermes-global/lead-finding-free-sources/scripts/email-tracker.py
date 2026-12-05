#!/usr/bin/env python3
"""Lightweight email open/click tracker — run as background daemon.
Usage: python3 email-tracker.py
Then embed in HTML emails: <img src="http://HOST:8089/track/open/EMAIL_UUID" width="1" height="1"/>
"""
import json, subprocess, os, uuid
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HOST = "127.0.0.1"
PORT = 8089

def log_event(email_id, event_type, extra=None):
    data = json.dumps(extra or {})
    sql = f"INSERT INTO lead_scraper.email_events (email_id, event_type, event_data) VALUES ('{email_id}', '{event_type}', '{data}'::jsonb);"
    if event_type == 'opened':
        update = f"UPDATE lead_scraper.emails SET open_count = open_count + 1, last_opened_at = NOW(), quality_boost = quality_boost + 5 WHERE id = '{email_id}';"
    elif event_type == 'bounced':
        update = f"UPDATE lead_scraper.emails SET bounce_count = bounce_count + 1, last_bounced_at = NOW(), quality_boost = GREATEST(quality_boost - 10, -50) WHERE id = '{email_id}';"
    elif event_type == 'clicked':
        update = f"UPDATE lead_scraper.emails SET quality_boost = quality_boost + 3 WHERE id = '{email_id}';"
    else:
        update = ""
    try:
        env = os.environ.copy()
        env.pop('PGPASSWORD', None)
        subprocess.run(['psql', '-U', 'successbrian', '-d', 'ecosystem_central', '-c', sql],
            capture_output=True, text=True, timeout=5, env=env)
        if update:
            subprocess.run(['psql', '-U', 'successbrian', '-d', 'ecosystem_central', '-c', update],
                capture_output=True, text=True, timeout=5, env=env)
        return True
    except:
        return False

class TrackerHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.strip('/').split('/')
        if len(path) >= 3 and path[0] == 'track':
            email_id = path[2]
            try:
                uuid.UUID(email_id)
                if path[1] == 'open':
                    log_event(email_id, 'opened', {'ip': self.client_address[0], 'ua': self.headers.get('User-Agent','')})
                    self.send_response(200)
                    self.send_header('Content-Type', 'image/gif')
                    self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
                    self.end_headers()
                    self.wfile.write(b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00\x21\xf9\x04\x00\x00\x00\x00\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b')
                elif path[1] == 'click':
                    dest = parse_qs(parsed.query).get('to', [''])[0]
                    log_event(email_id, 'clicked', {'destination': dest})
                    self.send_response(302)
                    self.send_header('Location', dest or 'https://oliabo.com')
                    self.end_headers()
                else:
                    self.send_response(404); self.end_headers()
            except ValueError:
                self.send_response(400); self.end_headers()
        else:
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "tracker_online"}).encode())
    def log_message(self, *args): pass

if __name__ == '__main__':
    server = HTTPServer((HOST, PORT), TrackerHandler)
    print(f"Tracker on http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
