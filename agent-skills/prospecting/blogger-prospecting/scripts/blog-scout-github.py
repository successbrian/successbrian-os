#!/usr/bin/env python3
"""Blog scout: GitHub topic search for personal blog repos to find bloggers with emails.

Usage: python3 blog-scout-github.py
Prereqs: psycopg2-binary installed, GitHub API access (60 req/hr unauthenticated).
Inserts new prospects into people.people + people.emails (source='blog-scout').

Method: Search GitHub for topic:personal-blog, topic:blog, topic:indieweb,
topic:personal-website, topic:notes repos → clone --depth=20 → git log %an|%ae
→ filter for personal email domains → validate names → insert into DB.

Works when blog sites have Cloudflare/PerimeterX bot detection blocking about pages.
"""
import subprocess, re, json, time, urllib.parse, psycopg2, psycopg2.extras

HB = "https://api.github.com"
PERSONAL_DOMAINS = ['gmail.com','googlemail.com','yahoo.com','hotmail.com','outlook.com',
                    'protonmail.com','icloud.com','me.com']
REJECT_DOMAINS = ['instance.com','sportsbots.xyz','mastodon.social','lemm.ee','a.gup.pe',
                  'bsky.brid.gy','anchor.fm','simplecast.com','transistor.fm','buzzsprout.com',
                  'libsyn.com','podbean.com','spreaker.com','megaphone.com','sportsbots.com',
                  'nyu.edu','iww.org','masto.ai','diggita.com','riseup.net','systemli.org',
                  'friendica.world','kunal-chowdhury.com','mastodon.world','lemmy.ml',
                  'powerplays.news','sfgate.com','google.com','apple.com']
BAD_NAMES = {'service','inc','llc','ltd','co','dev','ai','app','media','agency','cloud',
             'online','site','world','digital','solutions','systems','network','properties',
             'holding','capital','ventures','firm','hub','labs','xyz'}
BAD_KEYWORDS = ['agent','entrepreneur','robotics','blockchain','crypto','fintech',
                'mentor','coach','consultant','marketing','growth','seo','pr','agency',
                'software','app','platform','education','training','course','member']

def is_personal_email(e):
    if not e: return False
    if e.endswith('@users.noreply.github.com'): return False
    dom = e.split('@')[1].lower()
    if dom in REJECT_DOMAINS: return False
    if any(d in dom for d in ['.lan','.local','.home','.fritz.box','.myfip.net','.invalid','.test','.internal']): return False
    return any(e.endswith('@'+d) for d in PERSONAL_DOMAINS)

def extract_name(email, git_name):
    name = git_name or ''
    parts = name.strip().split()
    if len(parts) >= 2:
        fn, ln = parts[0], parts[-1]
        if len(fn) > 1 and len(ln) > 1 and fn.lower() not in BAD_NAMES and ln.lower() not in BAD_NAMES:
            return fn.capitalize(), ln.capitalize()
    if '@' in email:
        local = email.split('@')[0].lower()
        for prefix in ('dev.','dev-','io.','me.','co.','com.','blog.','writer.','author.'):
            if local.startswith(prefix): local = local[len(prefix):]
        eparts = re.split(r'[._-]', local)
        eparts = [p for p in eparts if len(p) > 2 and p not in ('dev','io','me','co','com','blog','writer','author','admin','info')]
        if len(eparts) >= 2:
            return eparts[0].capitalize(), ' '.join(p.capitalize() for p in eparts[1:])
    return None, None

def is_valid(first, last):
    if not first or not last: return False
    fl, ll = first.lower(), last.lower()
    if any(k in fl for k in BAD_KEYWORDS): return False
    if any(k in ll for k in BAD_KEYWORDS): return False
    if not re.match(r'^[A-Z][a-z]+$', first): return False
    if not re.match(r'^[A-Z][a-z]+$', last): return False
    return True

def main():
    queries = ['topic:personal-blog', 'topic:blog', 'topic:indieweb', 'topic:personal-website', 'topic:notes']
    conn = psycopg2.connect(host="127.0.0.1", port=5432, user="successbrian", dbname="people_unified")
    cur = conn.cursor()
    cur.execute("SELECT email FROM people.emails WHERE source='blog-scout'")
    existing_emails = set(r[0].lower() for r in cur.fetchall())
    
    found = []
    for q in queries:
        try:
            url = f"{HB}/search/repositories?q={urllib.parse.quote(q)}&sort=updated&per_page=10"
            result = subprocess.run(['curl','-s','-L','--max-time','20',url], capture_output=True, text=True, timeout=25)
            repos = json.loads(result.stdout).get('items',[])
            print(f"\n=== {q}: {len(repos)} repos ===")
        except Exception as e:
            print(f"API error for {q}: {e}")
            continue
        
        for repo in repos:
            owner = repo['owner']['login']
            name = repo['name']
            clone_url = f"https://github.com/{owner}/{name}.git"
            try:
                tmpdir = f"/tmp/bs2_{owner}_{name}"
                subprocess.run(['rm','-rf',tmpdir], timeout=5)
                r = subprocess.run(['git','clone','--depth=20','--no-checkout',clone_url,tmpdir],
                                   capture_output=True, text=True, timeout=20)
                if r.returncode != 0: continue
                r2 = subprocess.run(['git','-C',tmpdir,'log','--format=%an|%ae','-30'],
                                    capture_output=True, text=True, timeout=10)
                subprocess.run(['rm','-rf',tmpdir], timeout=5)
                for line in r2.stdout.strip().split('\n'):
                    if '|' not in line: continue
                    aname, aemail = line.split('|',1)
                    aemail = aemail.strip()
                    if not is_personal_email(aemail): continue
                    if aemail.lower() in existing_emails: continue
                    first, last = extract_name(aemail, aname)
                    if not is_valid(first, last): continue
                    found.append((first, last, aemail, f"github:{owner}/{name}"))
                    existing_emails.add(aemail.lower())
                    print(f"FOUND: {first} {last} <{aemail}> ({owner}/{name})")
            except Exception:
                pass
        time.sleep(3)
    
    inserted = 0
    for first, last, email, source in found:
        try:
            cur.execute(
                "INSERT INTO people.people (first_name, last_name, source, tags, status, created_date, extra_data) "
                "VALUES (%s, %s, 'blog-scout', ARRAY['blogger'], 'new', now(), %s) RETURNING id",
                (first, last, psycopg2.extras.Json({'source_repo': source, 'search_method': 'github-topic-search'}))
            )
            pid = cur.fetchone()[0]
            cur.execute("INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'blog-scout') ON CONFLICT DO NOTHING", (pid, email))
            cur.execute("UPDATE people.people SET primary_email=%s WHERE id=%s", (email, pid))
            conn.commit()
            inserted += 1
            print(f"INSERTED: {first} {last} | {email} (id={pid})")
        except psycopg2.IntegrityError:
            conn.rollback()
            print(f"DUPE: {first} {last}")
        except Exception as e:
            conn.rollback()
            print(f"ERROR: {e}")
    
    print(f"\n=== TOTAL: {inserted}/{len(found)} ===")
    cur.close()
    conn.close()

if __name__ == '__main__':
    main()
