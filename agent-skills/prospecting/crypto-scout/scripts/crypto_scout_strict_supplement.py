#!/usr/bin/env python3
"""Crypto Scout supplement — strict-quality pass over older real-name repos.
Rejects pseudonyms, titles, digit-leetspeak, lowercase names, corporate/burner/noreply emails.
Then dedups against DB and inserts only clean real-name leads.
Run: python3 crypto_scout_strict_supplement.py > /tmp/cs_supp_$(date +%s).log 2>&1
"""
import subprocess, os, re, unicodedata, time

TMP_DIR = "/tmp/cs_supplement"
os.makedirs(TMP_DIR, exist_ok=True)

REPOS = [
    "monero-project/monero",
    "dogecoin/dogecoin",
    "litecoin-project/litecoin",
    "bitcoinjs/bitcoinjs-lib",
    "zcash/halo2",
    "zcash/zcash",
    "cosmos/ibc-go",
    "ethereum/web3.py",
    "ethereum/consensus-specs",
    "web3/web3.js",
    "dashpay/dash",
    "namecoin/namecoin",
    "peercoin/peercoin",
    "vertcoin/vertcoin",
]

ROLE_PREFIXES = {"admin","info","support","sales","noreply","no-reply","donotreply",
    "bot","help","webmaster","postmaster","hostmaster","hello","kontakt","contact",
    "comments","team","hi","mail","enquiries","inquiries"}

LOW_SIGNAL = {"88.com","foxmail.com","qq.com","126.com","163.com","sina.com","sohu.com","yeah.net","live.cn"}

CORPORATE = {"google.com","example.com","example.org","test.com","microsoft.com","apple.com",
    "amazon.com","facebook.com","meta.com","netflix.com","ibm.com","oracle.com","intel.com"}

JUNK_WORDS = {"lnky","me0w","agent","user","unknown","anonymous","your","name","nobody",
    "someone","test","testuser","ghost","null","root","none","void","x","y","z",
    "0x","mr","ms","mrs","dr","miss","sir","prof"}

TITLE_TOKENS = {"mr","ms","mrs","dr","prof","miss","sir","st"}

def norm(s):
    n = unicodedata.normalize('NFKD', s).encode('ascii','ignore').decode('ascii')
    return n.replace("'","").replace(".","").strip().lower()

def strict_name_ok(name):
    """True if name looks like a real capitalized human name."""
    if not name or len(name) < 3:
        return False
    parts = name.split()
    suf = {"jr","sr","ii","iii","iv","v"}
    while parts and parts[-1].lower().rstrip('.') in suf:
        parts = parts[:-1]
    m = re.match(r'^(\S+)\s+\((.+)\)\s*$', name)
    if m:
        parts = m.group(2).strip().split()
    if len(parts) < 2:
        return False
    for t in parts:
        tl = t.lower().rstrip('.')
        if tl in JUNK_WORDS or tl in TITLE_TOKENS:
            return False
        if re.search(r'\d', t):
            return False
    first, last = parts[0], parts[-1]
    if not first[0].isupper() or not last[0].isupper():
        return False
    if len(first) < 2 or len(last) < 2:
        return False
    return True

def strict_email_ok(email):
    """True if email is a real personal deliverable address."""
    if not email:
        return False
    low = email.lower()
    if 'noreply' in low or 'users.noreply' in low or 'github' in low:
        return False
    local, _, domain = low.partition('@')
    if not domain:
        return False
    for p in ROLE_PREFIXES:
        if local == p or local.startswith(p + ".") or local.startswith(p + "_") or local.startswith(p + "-"):
            return False
    for d in LOW_SIGNAL:
        if domain.endswith(d):
            return False
    for d in CORPORATE:
        if domain.endswith(d) or domain == d:
            return False
    if domain.endswith(('.local','.lan','.internal','.test','.example','.localhost')):
        return False
    if re.match(r'^[\d.]+$', domain):
        return False
    if re.search(r'\d{5,}$', local):
        return False
    if not re.match(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$', email):
        return False
    return True

def check_repo_public(repo):
    url = f"https://github.com/{repo}"
    try:
        r = subprocess.run(["curl","-sL","-o","/dev/null","-w","%{http_code}","-m","15",
            "-H","User-Agent: crypto-scout/1.0",url], capture_output=True, text=True, timeout=20)
        return r.stdout.strip() == "200"
    except Exception:
        return False

def clone_repo(repo, depth=200):
    rn = repo.replace('/','_')
    cp = os.path.join(TMP_DIR, rn)
    if os.path.exists(cp):
        subprocess.run(["rm","-rf",cp])
    try:
        r = subprocess.run(["git","clone","--depth",str(depth),"--quiet",
            f"https://github.com/{repo}.git",cp], capture_output=True, text=True, timeout=200)
        if r.returncode != 0:
            return None
        lg = subprocess.run(["git","-C",cp,"log","--format=%aN|%aE","--all"],
            capture_output=True, text=True, timeout=60)
        authors = {}
        for line in lg.stdout.strip().split('\n'):
            if '|' not in line:
                continue
            nm, em = line.rsplit('|',1)
            nm, em = nm.strip(), em.strip()
            if strict_email_ok(em) and nm:
                if em not in authors or len(nm) > len(authors[em]):
                    authors[em] = nm
        return list(authors.items())
    except Exception:
        return None
    finally:
        if os.path.exists(cp):
            subprocess.run(["rm","-rf",cp])

def db_query(sql, timeout=30):
    r = subprocess.run(["psql","-h","/var/run/postgresql","-U","successbrian","-d","people_unified",
        "-t","-A","-c",sql], capture_output=True, text=True, timeout=timeout)
    return r.stdout.strip()

def main():
    t0 = time.time()
    print(f"=== Supplement strict-quality pass, {len(REPOS)} repos ===")
    cands = []
    for repo in REPOS:
        print(f"  [CHECK] {repo}...", end=" ", flush=True)
        if not check_repo_public(repo):
            print("skip (not public)")
            continue
        authors = clone_repo(repo)
        if authors is None:
            print("clone fail")
            continue
        ok = 0
        for em, nm in authors:
            if strict_name_ok(nm):
                parts = nm.split()
                first, last = parts[0], parts[-1]
                cands.append((first, last, em, nm))
                ok += 1
        print(f"OK ({len(authors)} authors, {ok} strict-valid)")
    print(f"\n{len(cands)} strict candidates ({time.time()-t0:.0f}s)")
    if not cands:
        print("NO candidates")
        return
    emails = sorted({c[2].lower() for c in cands})
    existing = set()
    for i in range(0, len(emails), 300):
        chunk = emails[i:i+300]
        inlist = ",".join("'" + e.replace("'","''") + "'" for e in chunk)
        res = db_query(f"SELECT lower(email) FROM people.emails WHERE lower(email) IN ({inlist});")
        for line in res.split('\n'):
            if line.strip():
                existing.add(line.strip().lower())
    fresh = [c for c in cands if c[2].lower() not in existing]
    print(f"{len(fresh)} after email dedup ({len(cands)-len(fresh)} dupes)")
    seen = set(); uniq = []
    for c in fresh:
        k = c[2].lower()
        if k not in seen:
            seen.add(k); uniq.append(c)
    seen_n = set(); final = []
    for c in uniq:
        nk = norm(c[0]+" "+c[1])
        if nk not in seen_n:
            seen_n.add(nk); final.append(c)
    print(f"{len(final)} after intra dedup")
    noncol = []
    for fn, ln, em, nm in final:
        res = db_query(f"SELECT 1 FROM people.people WHERE lower(first_name)=lower('{fn}') AND lower(last_name)=lower('{ln}') LIMIT 1;")
        if res.strip():
            print(f"  [COLLISION] {fn} {ln} skip")
            continue
        noncol.append((fn, ln, em, nm))
    print(f"{len(noncol)} after name collision")
    selected = noncol[:6]
    print(f"Selecting {len(selected)}:")
    for fn, ln, em, nm in selected:
        print(f"  -> {fn} {ln} | {em} | ({nm})")
    if len(selected) < 1:
        print("NOTHING to insert")
        return
    blocks = []
    for fn, ln, em, nm in selected:
        efn = fn.replace("'","''"); eln = ln.replace("'","''"); eem = em.replace("'","''")
        blocks.append(
            f"WITH ins AS (INSERT INTO people.people (first_name,last_name,source,tags,status) "
            f"VALUES ('{efn}','{eln}','crypto-scout',ARRAY['crypto','github','defi-dev'],'new') RETURNING id) "
            f"INSERT INTO people.emails (person_id,email,source) SELECT id,'{eem}','crypto-scout' FROM ins "
            f"ON CONFLICT DO NOTHING"
        )
    sql = ";\n".join(blocks) + ";"
    r = subprocess.run(["psql","-h","/var/run/postgresql","-U","successbrian","-d","people_unified","-c",sql],
        capture_output=True, text=True, timeout=60)
    print("insert stdout:", r.stdout)
    if r.stderr: print("insert stderr:", r.stderr)
    print("Verifying:")
    v = 0
    for fn, ln, em, nm in selected:
        efn=fn.replace("'","''"); eln=ln.replace("'","''"); eem=em.replace("'","''")
        res = db_query(f"SELECT p.id,p.first_name,p.last_name,e.email FROM people.people p JOIN people.emails e ON p.id=e.person_id WHERE p.first_name='{efn}' AND p.last_name='{eln}' AND e.email='{eem}' LIMIT 1;")
        if res.strip():
            print(f"  [OK] {res.strip()}")
            v += 1
        else:
            print(f"  [MISS] {fn} {ln} | {em}")
    print(f"=== SUPPLEMENT COMPLETE: {v}/{len(selected)} verified ===")

if __name__ == "__main__":
    main()
