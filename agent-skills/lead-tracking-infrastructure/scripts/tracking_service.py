#!/usr/bin/env python3
"""
Oliabo Outreach Tracking — writes to EXISTING email_recipients + link_click_events.

Endpoints:
  GET  /o/{recipient_id}.gif              — Open tracking pixel
  GET  /c/{recipient_id}?url=X            — Click redirect  
  POST /api/send                          — Record message sent
         Body: {"lead_id": 123, "agent_id": "oliabo-edina", "channel": "facebook"}

Uses existing tables — NO new tables created.
"""

import json, os, urllib.parse
from datetime import datetime, timezone
from http.server import HTTPServer, BaseHTTPRequestHandler
import psycopg2

DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_NAME = os.environ.get("DB_NAME", "ecosystem_central")
DB_USER = os.environ.get("DB_USER", "successbrian")
DB_PASS = os.environ.get("DB_PASS", os.environ.get("PGPASSWORD", "postgres"))

PIXEL_GIF = bytes([
    0x47, 0x49, 0x46, 0x38, 0x39, 0x61, 0x01, 0x00,
    0x01, 0x00, 0x80, 0x00, 0x00, 0xFF, 0xFF, 0xFF,
    0xFF, 0xFF, 0xFF, 0x21, 0xF9, 0x04, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x2C, 0x00, 0x00, 0x00, 0x00,
    0x01, 0x00, 0x01, 0x00, 0x00, 0x02, 0x02, 0x44,
    0x01, 0x00, 0x3B
])

def get_db():
    return psycopg2.connect(host=DB_HOST, dbname=DB_NAME, user=DB_USER, password=DB_PASS)


class TrackingHandler(BaseHTTPRequestHandler):
    def _parse_path(self):
        return [p for p in self.path.split("?")[0].split("/") if p]
    def _get_query(self):
        return urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
    def _get_body(self):
        length = int(self.headers.get("Content-Length", 0))
        return self.rfile.read(length) if length else b""
    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    def _send_gif(self):
        self.send_response(200)
        self.send_header("Content-Type", "image/gif")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(PIXEL_GIF)))
        self.end_headers()
        self.wfile.write(PIXEL_GIF)
    def _send_redirect(self, url):
        self.send_response(302)
        self.send_header("Location", url)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
    def _client_ip(self):
        forwarded = self.headers.get("X-Forwarded-For", "")
        return forwarded.split(",")[0].strip() if forwarded else self.client_address[0]

    def do_GET(self):
        parts = self._parse_path()
        if self.path == "/health":
            return self._send_json({"status": "ok"})
        # Open pixel: /o/{recipient_id}.gif → UPDATE email_recipients
        if len(parts) >= 1 and parts[0] == "o":
            try:
                rid = int(parts[1].replace(".gif", ""))
            except (ValueError, IndexError):
                return self._send_json({"error": "invalid recipient_id"}, 400)
            conn = get_db()
            with conn.cursor() as cur:
                cur.execute("UPDATE public.email_recipients SET opened_at=COALESCE(opened_at,NOW()), open_count=open_count+1, updated_at=NOW() WHERE id=%s", (rid,))
            conn.commit(); conn.close()
            return self._send_gif()
        # Click redirect: /c/{recipient_id}?url=X
        if len(parts) >= 1 and parts[0] == "c":
            try:
                rid = int(parts[1])
            except (ValueError, IndexError):
                return self._send_json({"error": "invalid recipient_id"}, 400)
            dest = self._get_query().get("url", [None])[0]
            if not dest:
                return self._send_json({"error": "missing url"}, 400)
            conn = get_db()
            with conn.cursor() as cur:
                cur.execute("UPDATE public.email_recipients SET clicked_at=COALESCE(clicked_at,NOW()), click_count=click_count+1, updated_at=NOW() WHERE id=%s RETURNING lead_id, agent_id", (rid,))
                row = cur.fetchone()
                if row:
                    cur.execute("INSERT INTO public.link_click_events (lead_id, agent_id, event_type, ip_address, user_agent, email_recipient_id) VALUES (%s,%s,'click',%s,%s,%s)", (row[0], row[1], self._client_ip(), self.headers.get("User-Agent",""), rid))
            conn.commit(); conn.close()
            return self._send_redirect(dest)
        self._send_json({"error": "not found"}, 404)

    def do_POST(self):
        if self.path == "/api/send":
            try:
                body = json.loads(self._get_body())
            except json.JSONDecodeError:
                return self._send_json({"error": "invalid JSON"}, 400)
            lead_id = body.get("lead_id")
            agent_id = body.get("agent_id", "unknown")
            channel = body.get("channel", "facebook")
            if not lead_id:
                return self._send_json({"error": "missing lead_id"}, 400)
            conn = get_db()
            with conn.cursor() as cur:
                cur.execute("INSERT INTO public.email_recipients (lead_id, agent_id, channel, status, sent_at) VALUES (%s,%s,%s,'sent',NOW()) RETURNING id", (lead_id, agent_id, channel))
                rid = cur.fetchone()[0]
            conn.commit(); conn.close()
            return self._send_json({"status": "sent", "recipient_id": rid, "lead_id": lead_id})
        self._send_json({"error": "not found"}, 404)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8090)
    p.add_argument("--host", type=str, default="0.0.0.0")
    args = p.parse_args()
    HTTPServer((args.host, args.port), TrackingHandler).serve_forever()

if __name__ == "__main__":
    main()
