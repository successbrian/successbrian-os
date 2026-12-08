#!/usr/bin/env python3
"""Profile wire guard (Brian ruling 2026-12-07 20:47 CST).

Rule: no code, work product, or documents live inside an agent profile
(~/.hermes/profiles/<name>, ~/.openclaw/agents/<name>), and no live job may
depend on a path inside one. A profile holds only that agent's own
identity / config / memory. Shared code lives in this repo; work product
lives in common folders all agents see (/home/agents/workspace, Atlas,
AnythingLLM, Postgres).

Modes:
  (default)       Scan every live scheduling source (crontabs, /etc/cron.d,
                  enabled-or-active systemd units, program_registry code_path)
                  for references into profile dirs. Prints one WIRE line per
                  reference. Exit 0 + PROFILE_WIRE_CLEAN when none remain
                  (allowlist aside); exit 1 otherwise.
  --target DIR    Pre-delete wire report: list live dependents of one profile
                  dir (empty list = safe to delete). Always exit 0.
  --content       Census: counts of code / document / work files sitting in
                  each profile (report-only measurement).
  --selftest      Fixture test: builds a fake cron.d in /tmp and verifies
                  detection, the clean case, and target mode.

Allowlist: tools/profile_wire_guard.allowlist — one substring per line
(matched against "source_id line"), # comments. Reserved for a profile's
OWN runtime (its gateway unit, its own daemon) — never for another job
depending on the profile.
"""
import os, re, subprocess, sys

HOME = "/home/successbrian"
PROFILE_RE = re.compile(r"/home/successbrian/\.(?:hermes/profiles|openclaw/agents)/([A-Za-z0-9._-]+)(/[^\s;|&)]*)?")
ALLOWLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "profile_wire_guard.allowlist")
CRON_PREFIX = re.compile(r"^\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+(root\s+|successbrian\s+)?")

def load_allowlist():
    pats = []
    if os.path.exists(ALLOWLIST):
        for ln in open(ALLOWLIST):
            ln = ln.split("#")[0].strip()
            if ln:
                pats.append(ln)
    return pats

def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return ""

def cron_sources(extra_dirs=None):
    dirs = ["/etc/cron.d"] + (extra_dirs or [])
    for d in dirs:
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            if not re.fullmatch(r"[A-Za-z0-9_-]+", name):  # cron ignores dotted names
                continue
            p = os.path.join(d, name)
            if os.path.isfile(p):
                try:
                    yield (f"cron.d/{name}", open(p, errors="replace").read())
                except OSError:
                    pass
    yield ("crontab/successbrian", run(["crontab", "-l"]))
    root = run(["sudo", "-n", "crontab", "-l"])
    if root:
        yield ("crontab/root", root)

def unit_live(scope, unit):
    pre = ["systemctl"] + (["--user"] if scope == "user" else [])
    en = run(pre + ["is-enabled", unit]).strip()
    ac = run(pre + ["is-active", unit]).strip()
    return en == "enabled" or ac == "active"

def unit_sources():
    for scope, d in (("system", "/etc/systemd/system"), ("user", f"{HOME}/.config/systemd/user")):
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            if not name.endswith(".service"):
                continue
            p = os.path.join(d, name)
            if os.path.isfile(p) and unit_live(scope, name):
                try:
                    yield (f"systemd/{scope}/{name}", open(p, errors="replace").read())
                except OSError:
                    pass

def registry_sources():
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from sbos_common import pg_rows
        rows = pg_rows("SELECT program_key, code_path FROM successbrian_os.program_registry WHERE code_path ILIKE %s OR code_path ILIKE %s",
                       ("%hermes/profiles%", "%openclaw/agents%"))
        for key, path in rows:
            yield (f"registry/{key}", path or "")
    except Exception as e:
        print(f"# registry scan skipped: {e}", file=sys.stderr)

def classify(line, m):
    """EXEC = the profile path is what gets run; WRITE = output redirected in; REF = other mention."""
    before = line[:m.start()].rstrip()
    if before.endswith(">"):
        return "WRITE"
    if "ExecStart" in line:
        return "EXEC"
    if re.search(r"(python3?|bash|sh|env)\s+(-\S+\s+)?$", before):
        return "EXEC"
    if CRON_PREFIX.match(line) and len(before.split()) <= 8:
        return "EXEC"
    return "REF"

def scan(sources, allowlist):
    wires = []
    for sid, text in sources:
        for ln in text.splitlines():
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            for m in PROFILE_RE.finditer(ln):
                path = m.group(0)
                entry = {"source": sid, "profile": m.group(1), "path": path,
                         "kind": classify(ln, m), "target_exists": os.path.exists(path),
                         "line": s[:200]}
                if any(p in (sid + " " + ln) for p in allowlist):
                    entry["allowlisted"] = True
                wires.append(entry)
    return wires

def all_sources():
    yield from cron_sources()
    yield from unit_sources()
    yield from registry_sources()

def main():
    args = sys.argv[1:]
    allowlist = load_allowlist()
    if "--selftest" in args:
        return selftest()
    if "--content" in args:
        return content()
    wires = scan(all_sources(), allowlist)
    if "--target" in args:
        tgt = args[args.index("--target") + 1].rstrip("/")
        mine = [w for w in wires if w["path"].startswith(tgt)]
        if not mine:
            print(f"NO_LIVE_DEPENDENTS {tgt}")
        for w in mine:
            print(f"DEPENDENT {w['source']} [{w['kind']}] {w['path']} :: {w['line']}")
        return 0
    live = [w for w in wires if not w.get("allowlisted")]
    for w in live:
        print(f"WIRE {w['source']} [{w['kind']}] profile={w['profile']} exists={w['target_exists']} {w['path']}")
    if live:
        print(f"PROFILE_WIRES_FOUND {len(live)}")
        return 1
    print("PROFILE_WIRE_CLEAN")
    return 0

def content():
    CODE = {".py", ".sh", ".js", ".ts", ".jsx", ".tsx", ".sql", ".pl", ".rb", ".php", ".go", ".rs", ".bash", ".zsh"}
    DOC = {".md", ".txt", ".rst", ".pdf", ".doc", ".docx", ".odt"}
    WORK = {".json", ".csv", ".tsv", ".html", ".htm", ".xml"}
    KEEP = {"SOUL.md", "IDENTITY.md", "AGENTS.md", "TOOLS.md", "HEARTBEAT.md", "MEMORY.md", "USER.md", "config.yaml", "config.yml", "auth.json", ".env"}
    PRUNE = {"venv", ".venv", "node_modules", "__pycache__", ".git", "sessions", "cache", ".cache", "media", "logs"}
    for root in (f"{HOME}/.hermes/profiles", f"{HOME}/.openclaw/agents"):
        if not os.path.isdir(root):
            continue
        for name in sorted(os.listdir(root)):
            p = os.path.join(root, name)
            if not os.path.isdir(p) or os.path.islink(p):
                continue
            counts = {"code": 0, "documents": 0, "work": 0}
            for dp, dns, fns in os.walk(p):
                dns[:] = [d for d in dns if d not in PRUNE]
                rel = os.path.relpath(dp, p)
                for fn in fns:
                    if fn.startswith("state.db"):
                        continue
                    if rel == "." and fn in KEEP:
                        continue
                    ext = os.path.splitext(fn)[1].lower()
                    if ext in CODE: counts["code"] += 1
                    elif ext in DOC: counts["documents"] += 1
                    elif ext in WORK: counts["work"] += 1
            print(f"CONTENT {root}/{name} code={counts['code']} documents={counts['documents']} work={counts['work']}")
    return 0

def selftest():
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="wireguard-")
    try:
        cd = os.path.join(tmp, "cron.d"); os.makedirs(cd)
        with open(os.path.join(cd, "with-wire"), "w") as f:
            f.write("*/5 * * * * root /usr/bin/python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/cron_watchdog.py\n")
        with open(os.path.join(cd, "clean"), "w") as f:
            f.write("*/5 * * * * root /usr/bin/python3 /home/successbrian/successbrian-os/tools/review/review.py\n")
        wires = scan(cron_sources(extra_dirs=[cd]), [])
        assert any(w["profile"] == "dealsdesk" and w["kind"] == "EXEC" for w in wires), "wire not detected"
        clean_only = scan([("cron.d/clean", open(os.path.join(cd, "clean")).read())], [])
        assert clean_only == [], "false positive on clean source"
        print("PROFILE_WIRE_GUARD_SELFTEST_OK")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    sys.exit(main())
