#!/usr/bin/env python3
"""Verify quality of Vera News Intelligence entities. Flags garbage records."""
import sys, psycopg2
from datetime import datetime, timedelta

DB_PEOPLE = "host=localhost dbname=people_unified user=successbrian password=gamma_access_2026"

GARBAGE_WORDS = {'growth','record','historic','first','driving','made','win','buy','sell',
    'to','the','and','for','on','in','up','down','needs','hat','work','persistent',
    'supply','issues','joint','mid','potential','not','lose','can','it','just',
    'their','don','this','also','then','than','but','with','from','into','onto'}

def is_garbage(first, last):
    fn = (first or '').strip().lower()
    ln = (last or '').strip().lower()
    if fn in GARBAGE_WORDS: return True, "common word first_name"
    if ln in GARBAGE_WORDS: return True, "common word last_name"
    if len(fn) <= 3 or len(ln) <= 3: return True, "too short"
    if ' ' not in (first or '').strip() and len(first.strip()) > 4:
        return True, "single word (likely phrase)"
    return False, ''

def main():
    hours = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    since = datetime.now() - timedelta(hours=hours)
    conn = psycopg2.connect(DB_PEOPLE)
    try:
        cur = conn.cursor()
        cur.execute("""SELECT id, first_name, last_name, primary_email FROM people.people
            WHERE source='news_discovery' AND created_date > %s ORDER BY id""", [since])
        rows = cur.fetchall()
        if not rows:
            print("No news_discovery people since " + since.strftime('%Y-%m-%d %H:%M'))
            return
        total = len(rows)
        garbage, valid = [], []
        for pid, fn, ln, em in rows:
            bad, reason = is_garbage(fn, ln)
            (garbage if bad else valid).append((pid, fn, ln, em, reason))
        print("\n=== Vera News Entity Quality (" + str(hours) + "h) ===")
        print("Total: " + str(total) + " | Valid: " + str(len(valid)) + " (" + str(int(100*len(valid)/total)) + "%) | GARBAGE: " + str(len(garbage)) + " (" + str(int(100*len(garbage)/total)) + "%)")
        if garbage:
            print("--- GARBAGE ---")
            for pid, fn, ln, em, r in garbage[:25]:
                print("  ID " + str(pid) + ": " + str(fn) + " " + str(ln) + " -- " + r)
        if valid:
            print("--- VALID ---")
            for pid, fn, ln, em, r in valid[:15]:
                print("  ID " + str(pid) + ": " + str(fn) + " " + str(ln) + " -- " + (str(em) if em else 'none'))
        cur.execute("""SELECT id, name FROM people.organizations
            WHERE source='news_discovery' AND created_at > %s ORDER BY id""", [since])
        orgs = cur.fetchall()
        print("--- COMPANIES ---")
        for oid, name in orgs:
            flag = "GARBAGE" if name.lower() in {'the group','the company','ai company'} else "OK"
            print("  ID " + str(oid) + ": " + name + " -- " + flag)
        g_pct = 100 * len(garbage) / total
        print("\n=== VERDICT: " + ("UNHEALTHY" if g_pct > 30 else "HEALTHY") + " (" + str(int(g_pct)) + "% garbage) ===")
        if g_pct > 30:
            print("ACTION: Expand EXCLUDE_TERMS. See references/vera-news-quality-sep17.md")
    finally:
        conn.close()

if __name__ == '__main__':
    main()
