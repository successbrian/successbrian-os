#!/usr/bin/env python3
"""Auto-huddle ad-hoc verification — run after any auto_huddle.py execution.
Verifies: script patch, Ollama service, session state, second_brain writes, close-out tasks.
Usage: python3 verify-auto-huddle.py"""
import subprocess, sqlite3, sys, time

results = []
def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))

print("=== AUTO-HUDDLE VERIFICATION ===")

# 1. Script patch
print("\n1. Script patch (Gemini fail-fast)")
script = open("/home/successbrian/scripts/auto_huddle.py").read()
check("Gemini probe exists", "API key validation" in script and "probe" in script.lower())
check("Skips on 400/401/403", all(x in script for x in ["400", "401", "403"]))
check("Ollama endpoint intact", "localhost:11434/api/chat" in script)

# 2. Ollama service
print("\n2. Ollama service")
r = subprocess.run(["ss", "-tlnp"], capture_output=True, text=True, timeout=5)
check("Listening on 11434", "11434" in r.stdout)
r = subprocess.run(["ps", "aux"], capture_output=True, text=True, timeout=5)
check("ollama serve running", any("ollama serve" in l for l in r.stdout.split("\n")))

# 3. Session state (latest huddle session)
print("\n3. Huddle session state")
conn = sqlite3.connect("/home/successbrian/ecosystem_central.db")
c = conn.cursor()
c.execute("SELECT id, right_agent, status FROM huddle_sessions ORDER BY id DESC LIMIT 1")
sid, rname, status = c.fetchone()
check("Session exists", sid is not None, f"id={sid}")
check("Session active", status == "active", f"status={status}")
c.execute("SELECT COUNT(DISTINCT agent) FROM huddle_messages WHERE session_id = ?", (sid,))
vp_count = c.fetchone()[0]
check("Has VP responses", vp_count >= 3, f"{vp_count} VPs")
conn.close()

# 4. Second brain write-backs (PostgreSQL)
print("\n4. Second brain write-backs")
expected = ["gemini-api-key-invalid", "ollama-restart", "auto-huddle", "incomplete-huddle", "gemini-failfast"]
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "successbrian", "-d", "ecosystem_central", "-t", "-A", "-c",
     "SELECT topic FROM altair.second_brain WHERE created_at > NOW() - INTERVAL '60 minutes'"],
    capture_output=True, text=True, timeout=10)
topics = [l.strip() for l in r.stdout.strip().split("\n") if l.strip()]
found = [t for t in expected if any(t in tpc for tpc in topics)]
check(f"Second brain ({len(found)}/{len(expected)})", len(found) >= 3, str(found))

# 5. Close-out artifacts (PostgreSQL)
print("\n5. Session close-out")
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "successbrian", "-d", "ecosystem_central", "-t", "-A", "-c",
     "SELECT COUNT(*) FROM altair.agent_dreams WHERE created_at > NOW() - INTERVAL '60 minutes'"],
    capture_output=True, text=True, timeout=10)
check("Agent dream written", int(r.stdout.strip()) >= 1)
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "successbrian", "-d", "ecosystem_central", "-t", "-A", "-c",
     "SELECT COUNT(*) FROM altair.knowledge_bridge WHERE created_at > NOW() - INTERVAL '60 minutes' AND sender='altair' AND target='all'"],
    capture_output=True, text=True, timeout=10)
check("KB broadcast", int(r.stdout.strip()) >= 1)

# Summary
passed = sum(1 for _, ok, _ in results if ok)
total = len(results)
print(f"\n=== {passed}/{total} CHECKS PASSED ===")
sys.exit(0 if passed == total else 1)