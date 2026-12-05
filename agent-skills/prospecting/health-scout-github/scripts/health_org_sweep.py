#!/usr/bin/env python3
"""Health-scout big-org contributor sweep — Aug 19, 2026.

Mines the FULL contributor lists (git log --all) of the big CGM orgs that were
flagged as NOT-yet-fully-mined by the Aug 18 run: xDrip, OpenAPS/oref0, LoopKit.
Plus inserts the ~10 confirmed-unmined Nightscout contributors identified Aug 18.

Dedup is by EMAIL (not name) — name lookup times out on the 210M-row people table.
Zero GitHub core-API calls (pure git clone over https).

POST-RUN STEP (required): multi-email authors land as SEPARATE person rows.
Consolidate them after each run by re-pointing emails to the kept person and
deleting the orphan: UPDATE people.emails SET person_id=<keep> WHERE person_id=<dup>
then DELETE FROM people.people WHERE id=<dup>. (Do NOT delete emails — the
unindexed people.pipelines.email_id FK scan hangs under load.) See
references/health-scout-aug19-run3.md for the working consolidation pattern.
"""
import subprocess, os, re, sys, json, time

PG = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified", "-q", "-t", "-A"]

BAD_EMAILS = ['noreply.github.com', 'users.noreply.github.com', 'users.noreply.huggingface.co',
              'action@github.com', 'example.com', 'example.org', 'test.com', 'localhost.localdomain',
              '.home', '.lan', '.internal', 'health-scout.local', 'github.localhost']
BAD_NAMES = ['dependabot', 'bot', 'github-actions', 'renovate', 'codecov', 'semantic-release',
             'imgbot', 'auto-merge', 'greenkeeper', 'cursor', 'windsurf', 'copilot', 'cline', 'aider',
             'devin', 'your name', 'first last', 'john doe', 'name surname', 'unknown', 'github']
DEGREE_SUFFIX = re.compile(r'\s+(MPH|MD|PhD|RN|MSc|DrPH|DNP|PA-C|DO|MBBS|MSW|RD|DPT)\b', re.IGNORECASE)
DEGREE_SUFFIX_DOTS = re.compile(r'\s+(M\.S\.|B\.S\.|Ph\.D\.|M\.D\.|Sc\.D\.)\b', re.IGNORECASE)
TITLE_PREFIX = {'dr', 'mr', 'mrs', 'ms', 'prof'}


def pg(sql):
    r = subprocess.run(PG + ["-c", sql], capture_output=True, text=True, timeout=15)
    if r.returncode != 0 and "ERROR" in (r.stderr or ""):
        return f"ERR:{r.stderr.strip()[:120]}"
    return (r.stdout or "").strip()


def email_exists(email):
    out = pg(f"SELECT COUNT(*) FROM people.emails WHERE email='{email.replace(chr(39), chr(39)*2)}';")
    return out.isdigit() and int(out) > 0


def is_bad_email(email):
    if not email or '@' not in email:
        return True
    el = email.lower()
    for b in BAD_EMAILS:
        if b in el:
            return True
    domain = el.split('@')[1]
    if '.' not in domain:
        return True
    for tld in ('.local', '.home', '.lan', '.internal'):
        if domain.endswith(tld):
            return True
    if re.search(r'@\d+-\d+-\d+-\d+\.', el):
        return True
    return False


def clean_name(name):
    name = name.split('(')[0].split('|')[0].strip()
    name = re.sub(r'\s*\[.*?\]\s*', ' ', name).strip()
    name = DEGREE_SUFFIX.sub('', name)
    name = DEGREE_SUFFIX_DOTS.sub('', name)
    return name.rstrip(',').strip()


def is_bad_name(name):
    if not name:
        return True
    nl = name.lower()
    for b in BAD_NAMES:
        if b in nl:
            return True
    parts = clean_name(name).split()
    if len(parts) < 2 or len(parts[0]) < 2 or len(parts[-1]) < 2:
        return True
    if parts[0].rstrip('.').lower() in TITLE_PREFIX:
        parts = parts[1:]
        if len(parts) < 2:
            return True
    return False


def split_name(name):
    parts = clean_name(name).split()
    if parts[0].rstrip('.').lower() in TITLE_PREFIX:
        parts = parts[1:]
    return parts[0], ' '.join(parts[1:])


def insert_person(fn, ln, tags_sql):
    fn = fn.replace("'", "''")
    ln = ln.replace("'", "''")
    out = pg(f"INSERT INTO people.people (first_name, last_name, source, tags, status) "
             f"VALUES ('{fn}', '{ln}', 'health-scout', ARRAY[{tags_sql}], 'new') RETURNING id;")
    for line in out.split('\n'):
        line = line.strip()
        if line.isdigit():
            return int(line)
    return None


def insert_email(pid, email):
    pg(f"INSERT INTO people.emails (person_id, email, source) "
       f"VALUES ({pid}, '{email.replace(chr(39), chr(39)*2)}', 'health-scout') ON CONFLICT DO NOTHING;")


def clone_contributors(full_name, workdir):
    """Blobless clone (full commit history, no blobs) -> unique (name, email)."""
    slug = full_name.replace('/', '__')
    dest = os.path.join(workdir, slug)
    if not os.path.isdir(os.path.join(dest, '.git')):
        r = subprocess.run(['git', 'clone', '--quiet', '--filter=blob:none', '--no-checkout',
                            f'https://github.com/{full_name}.git', dest],
                           capture_output=True, timeout=240)
        if r.returncode != 0:
            # fallback to shallow
            r2 = subprocess.run(['git', 'clone', '--quiet', '--depth', '300', '--no-checkout',
                                 f'https://github.com/{full_name}.git', dest],
                                capture_output=True, timeout=240)
            if r2.returncode != 0:
                return [], f"clone-fail"
    r = subprocess.run(['git', '-C', dest, 'log', '--all', '--format=%an|%ae'],
                       capture_output=True, text=True, timeout=60)
    seen = set()
    pairs = []
    for line in r.stdout.splitlines():
        if '|' not in line:
            continue
        name, email = line.split('|', 1)
        name = name.strip()
        email = email.strip()
        if is_bad_email(email) or is_bad_name(name):
            continue
        key = f"{name.lower()}|{email.lower()}"
        if key in seen:
            continue
        seen.add(key)
        pairs.append((name, email))
    return pairs, None


def main():
    workdir = '/tmp/health_sweep'
    os.makedirs(workdir, exist_ok=True)

    # ── Known unmined Nightscout contributors (identified Aug 18, verified unmined today) ──
    known = [
        ("Ingo", "Reitz", "9l@9lo.re", "'health','diabetes','cgm'"),
        ("Jörg", "Schömer", "joerg@joerg-schoemer.de", "'health','diabetes','cgm'"),
        ("Daniel", "Scrivano", "daniel@danielscrivano.com", "'health','diabetes','cgm'"),
        ("Marcin", "Juraszek", "mail@marcinjuraszek.com", "'health','diabetes','cgm'"),
        ("Michael", "Kroes", "michael@kroes.email", "'health','diabetes','cgm'"),
        ("Lennart", "Goedhart", "lennart@omnibase.com.au", "'health','diabetes','cgm'"),
        ("Matthew", "Dawson", "matthew@mjdsystems.ca", "'health','diabetes','cgm'"),
        ("Jakob", "Sandberg", "jakobs@zillowgroup.com", "'health','diabetes','cgm'"),
        ("Daniel", "Cosby", "daniel@northflank.com", "'health','diabetes','cgm'"),
        ("Jakub", "Kuczys", "me@jacken.men", "'health','diabetes','cgm'"),
    ]

    # ── Big CGM orgs to sweep (full contributor lists) ──
    orgs = [
        'NightscoutFoundation/xDrip',
        'openaps/oref0',
        'LoopKit/Loop',
        'openaps/openaps',
    ]

    inserted = []
    skipped = []
    failed = []

    # Insert known Nightscout leads
    print("=== Known Nightscout contributors ===", file=sys.stderr)
    for fn, ln, email, tags in known:
        if email_exists(email):
            skipped.append(f"{fn} {ln} ({email})")
            print(f"  SKIP(dupe-email): {fn} {ln} <{email}>", file=sys.stderr)
            continue
        pid = insert_person(fn, ln, tags)
        if pid:
            insert_email(pid, email)
            inserted.append(f"{fn} {ln} <{email}> id={pid}")
            print(f"  INSERTED: {fn} {ln} <{email}> id={pid}", file=sys.stderr)
        else:
            failed.append(f"{fn} {ln}")
            print(f"  FAILED: {fn} {ln}", file=sys.stderr)

    # Sweep big orgs
    print("=== Big-org contributor sweep ===", file=sys.stderr)
    for org in orgs:
        print(f"  cloning {org} ...", file=sys.stderr)
        pairs, err = clone_contributors(org, workdir)
        if err:
            print(f"    {err}", file=sys.stderr)
            continue
        print(f"    {org}: {len(pairs)} raw contributors", file=sys.stderr)
        new_cnt = 0
        for name, email in pairs:
            if email_exists(email):
                continue
            fn, ln = split_name(name)
            if not fn or not ln:
                continue
            pid = insert_person(fn, ln, "'health','diabetes','cgm'")
            if pid:
                insert_email(pid, email)
                inserted.append(f"{fn} {ln} <{email}> id={pid} [{org}]")
                new_cnt += 1
        print(f"    -> {new_cnt} net-new", file=sys.stderr)

    print("\n=== SUMMARY ===", file=sys.stderr)
    print(f"INSERTED: {len(inserted)}", file=sys.stderr)
    for x in inserted:
        print(f"  + {x}", file=sys.stderr)
    print(f"SKIPPED(dupe email): {len(skipped)}", file=sys.stderr)
    print(f"FAILED: {len(failed)}", file=sys.stderr)

    # Final counts
    print(f"people_total={pg('SELECT COUNT(*) FROM people.people WHERE source=' + chr(39) + 'health-scout' + chr(39) + ';')}", file=sys.stderr)
    print(f"emails_total={pg('SELECT COUNT(*) FROM people.emails WHERE source=' + chr(39) + 'health-scout' + chr(39) + ';')}", file=sys.stderr)


if __name__ == '__main__':
    main()
