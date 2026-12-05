#!/usr/bin/env python3
"""GitHub blog-platform repo harvest — clone shallow, extract git author emails,
filter bots/company/invalid, emit qualified (name, email) candidates.

Reusable core of the blog-scout GitHub technique. Edit REPOS + DEPTH, then run:

    python3 github_blog_repo_harvest.py        # -> /tmp/blogscout/harvest.json

Then hand-review the JSON (drop project-org/company emails, pseudonyms, any
remaining single-letter names or honorifics) and insert with the companion
template templates/blog_scout_insert.py.

Cron-mode note: run as a .py file (python3 -c / heredocs / curl|python3 are all
blocked in cron). This script writes its own output file — no pipes.
"""
import subprocess, re, json, os

REPOS = [
    # ("org", "repo") — replace with the batch for this run
    ("pixelfed", "pixelfed"),
    ("friendica", "friendica"),
]
DEPTH = 200            # --depth=200 surfaces community contributors; 50 = core-only
BASE = "/tmp/blogscout"

# Email local-parts that are generic/role accounts, not a person.
BOT_LOCAL = re.compile(r'^(noreply|no-reply|donotreply|do-not-reply|bot|bots|dependabot|renovate|'
                       r'support|info|contact|admin|team|hello|hi|dev|github|git|deploy|'
                       r'webmaster|postmaster|owner|office|sales|service|help|feedback|'
                       r'hosted|translations|i18n|mail|automation|autoreply)$', re.I)

# Domains / patterns to reject: bot mail, disposable, invalid, institutional.
BOT_DOMAIN = re.compile(r'(noreply|no-reply|donotreply|do-not-reply|\.invalid$|localhost|'
                        r'example\.(com|org|net)|users\.noreply\.github\.com|weblate\.org|'
                        r'git\.wordpress\.org|@github\.com$|github\.com$|\.local$|\.arpa$|'
                        r'spamgourmet\.com|\.edu($|\.)|ac\.in$|ac\.uk$|epfl\.ch$|gtu\.ge$|'
                        r'weblate\.)', re.I)

NAME_BAD = re.compile(r'[<>]|onerror|alert\(|javascript:|script', re.I)

BAD_TOKENS = {'weblate', 'hosted weblate', 'the team', 'github', 'dependabot', 'renovate',
              'unknown', 'anonymous', 'root', 'admin', 'administrator', 'user', 'test',
              'guest', 'actions', 'bot'}

# First-name artifacts/pseudonyms seen in git author fields ("Blue Mouse", "Rm Yakovenko").
PSEUDONYM_FIRST = {'blue', 'rm'}


def is_bot_name(name):
    n = name.lower()
    if NAME_BAD.search(name):
        return True
    toks = n.split()
    if n in BAD_TOKENS or (toks and toks[0] in BAD_TOKENS):
        return True
    if 'bot' in toks:
        return True
    return False


def classify_email(email):
    e = email.strip().lower()
    if not e or '@' not in e:
        return None
    local, _, domain = e.partition('@')
    if not domain or '.' not in domain:
        return None
    if BOT_DOMAIN.search(e) or BOT_DOMAIN.search(domain):
        return None
    if BOT_LOCAL.match(local):
        return None
    return local, domain


def clean_name(raw):
    name = re.sub(r'\s*\[.*?\]\s*', ' ', raw).strip()               # "Matt Wicks [SSW]" -> "Matt Wicks"
    name = re.sub(r'^(Dr|Mr|Ms|Mrs)\.?\s+', ' ', name, flags=re.I).strip()  # strip honorifics
    name = re.sub(r'\s+', ' ', name)
    # strip trailing single-letter initials ("Felipe Espinosa C." -> "Felipe Espinosa")
    while len(name.split()) >= 2 and re.fullmatch(r'[A-Za-z]\.?', name.split()[-1]):
        name = ' '.join(name.split()[:-1])
    return name.strip()


def qualifies(name, email):
    if not name or not email:
        return False
    if is_bot_name(name):
        return False
    if classify_email(email) is None:
        return False
    parts = name.split()
    if len(parts) < 2:
        return False
    if name.isupper():
        return False
    if parts[0].lower() in PSEUDONYM_FIRST:
        return False
    for tok in parts:
        if len(tok) == 1:
            continue
        if tok == tok.lower() and not tok[0].isupper():  # fully-lowercase token ("zard")
            return False
    if re.search(r'[0-9_]', name):
        return False
    return True


def split_name(name):
    parts = name.split()
    return parts[0], ' '.join(parts[1:])


def parse_author(line):
    if '|' not in line:
        return None
    name, _, email = line.rpartition('|')
    return clean_name(name), email.strip().lower()


def main():
    os.makedirs(BASE, exist_ok=True)
    out = {}
    for org, repo in REPOS:
        repodir = os.path.join(BASE, repo)
        url = f"https://github.com/{org}/{repo}.git"
        if os.path.isdir(repodir):
            subprocess.run(["git", "-C", repodir, "fetch", f"--depth={DEPTH}"], capture_output=True)
        else:
            r = subprocess.run(["git", "clone", f"--depth={DEPTH}", "--quiet", url, repodir],
                               capture_output=True, text=True)
            if r.returncode != 0:
                print(f"### {org}/{repo}: CLONE FAIL: {r.stderr.strip()[:200]}")
                continue
        log = subprocess.run(["git", "-C", repodir, "log", "--format=%an|%ae"],
                             capture_output=True, text=True)
        authors = {}
        for line in log.stdout.splitlines():
            pa = parse_author(line)
            if not pa:
                continue
            name, email = pa
            if qualifies(name, email):
                authors[email] = name  # dedupe by email within repo
        cands = []
        for email, name in authors.items():
            first, last = split_name(name)
            cands.append({"first": first, "last": last, "email": email, "repo": f"{org}/{repo}"})
        out[f"{org}/{repo}"] = cands
        print(f"### {org}/{repo}: {len(cands)} qualified candidates")
    json.dump(out, open(os.path.join(BASE, "harvest.json"), "w"), indent=2)
    total = sum(len(v) for v in out.values())
    print(f"### TOTAL qualified: {total}")


if __name__ == "__main__":
    main()
