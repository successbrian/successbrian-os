#!/usr/bin/env python3
"""intake_api.py — the alpha-side Snappy Intake shim (people_api pattern).

Pure stdlib, binds 127.0.0.1 ONLY, port 8012, run by the
snappy-intake-api.service systemd user unit. RoadChat (web + TUI)
reaches it through the same tunnel-mouth doctrine as people_api
(:8011): on the road, "home" is local, so the shim is local. No
credentials of its own — it sits behind the loopback bind and the
tunnel, exactly like the people shim.

Routes:
  GET  /health
  POST /intake      {surface, agent, session_key, text}
                    -> {intake_id, goal_id, pm_task_id, ack, status}
  GET  /deliveries?surface=&session_key=&take=1
                    -> ready follow-up deliveries for that session
  GET  /intake?id=  -> the intake row's status
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, "/home/successbrian/successbrian-os/tools")
sys.path.insert(0, "/home/successbrian/successbrian-os/tools/intake")
import snappy_core as C  # noqa: E402


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        try:
            if u.path == "/health":
                return self._json({"ok": True,
                                   "service": "snappy-intake"})
            if u.path == "/deliveries":
                surface = (q.get("surface") or [""])[0]
                session = (q.get("session_key") or [""])[0]
                take = (q.get("take") or ["0"])[0] == "1"
                return self._json({"deliveries":
                                   C.pending_deliveries(surface,
                                                        session,
                                                        take=take)})
            if u.path == "/intake":
                iid = (q.get("id") or [""])[0]
                import sbos_common as S
                rows = S.pg_rows(
                    "SELECT id, surface, agent, status, goal_id, "
                    "pm_task_id, result_text FROM "
                    "successbrian_os.snappy_intakes WHERE id = %s",
                    (iid,))
                return self._json({"intake": rows})
            return self._json({"error": "no such route"}, 404)
        except Exception as e:
            return self._json({"error": str(e)}, 500)

    def do_POST(self):
        u = urlparse(self.path)
        if u.path != "/intake":
            return self._json({"error": "no such route"}, 404)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(n) or b"{}")
            text = (data.get("text") or "").strip()
            if not text:
                return self._json({"error": "empty text"}, 400)
            out = C.create_intake(
                surface=data.get("surface") or "roadchat-web",
                agent=data.get("agent") or "altair",
                session_key=data.get("session_key") or "",
                text=text,
                owner=data.get("owner") or "worker")
            return self._json(out)
        except Exception as e:
            return self._json({"error": str(e)}, 500)


def selftest():
    assert Handler is not None
    print("intake_api selftest OK")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(selftest())
    C.ensure_tables()
    ThreadingHTTPServer(("127.0.0.1", 8012), Handler).serve_forever()
