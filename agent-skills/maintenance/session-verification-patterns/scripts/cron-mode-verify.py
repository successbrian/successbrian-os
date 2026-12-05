#!/usr/bin/env python3
"""Cron-mode verification template. Use when execute_code is BLOCKED (cron jobs).

Pattern:
1. Write via write_file to /tmp/hermes-verify-<name>.py
2. Run via terminal: python3 /tmp/hermes-verify-<name>.py
3. Clean up: rm -f /tmp/hermes-verify-<name>.py

Verifies DB entries, file states, process status, A2A alert files.
Exits 0 if all checks PASS, 1 otherwise."""
import psycopg2, os, sys

def main():
    results = []
    try:
        conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="altair")
        cur = conn.cursor()
        cur.execute("SELECT id, check_name, status FROM monitoring_system_health WHERE check_name='pipeline_health_check_20260920_0138'")
        r = cur.fetchone()
        results.append(('PASS' if r and r[2]=='CRITICAL' else 'FAIL', f'monitoring_system_health id={r[0] if r else None}'))
        cur.execute("SELECT id FROM knowledge_bridge WHERE target='meghan-alpha' AND message LIKE '%CRITICAL PIPELINE%'")
        r = cur.fetchone()
        results.append(('PASS' if r else 'FAIL', f'knowledge_bridge escalation id={r[0] if r else None}'))
        cur.close(); conn.close()
    except Exception as e:
        results.append(('ERROR', str(e)))
    for path in ['/home/successbrian/.a2a-alert', '/home/successbrian/A2A-INBOX.md']:
        s = os.path.getsize(path) if os.path.exists(path) else -1
        results.append(('PASS' if s==0 else 'FAIL', f'{os.path.basename(path)}: {s} bytes'))
    for status, msg in results:
        print(f'{status}: {msg}')
    all_pass = all(s=='PASS' for s,_ in results)
    print(f'OVERALL: {"ALL VERIFIED" if all_pass else "SOME FAILED"}')
    sys.exit(0 if all_pass else 1)

if __name__ == '__main__':
    main()