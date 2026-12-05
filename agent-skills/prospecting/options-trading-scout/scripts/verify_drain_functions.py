#!/usr/bin/env python3
"""Re-runnable verification for drain_netnew_reserves.py (ad-hoc, NOT a test suite).

Run this AFTER any edit to drain_netnew_reserves.py — especially regex or
name-recovery changes — and before trusting a drain run. It catches the two
silent-breakage classes seen in cycle 82:

  1. Patch-tool double-escaped regexes: the whitespace-collapse / digit-rejection
     patterns land with an extra backslash and match a literal backslash, so
     normalize_name silently degrades with NO error.
  2. camelCase name-recovery run against a lowercased local-part: the
     ^[a-z]+[A-Z] signal is destroyed and recover_name_from_email silently
     returns the raw handle.

It also does a zero-write end-to-end dry run (cap=0) against the live DB with a
synthetic reserve file to prove the blocked-domain filter, email dedup, and
repo-relevance filter all fire and that nothing is inserted.

Usage:  python3 verify_drain_functions.py
Exit 0 = all checks passed; exit 1 = at least one failure.
Leaves no rows behind (cap=0) and asserts the options-scout count is unchanged.
"""
import importlib.util, json, os, py_compile, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DRAIN = os.path.join(HERE, "drain_netnew_reserves.py")

failures = []
def check(label, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {label}" + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        failures.append(label)

# ---- 1. compile ----
try:
    py_compile.compile(DRAIN, doraise=True)
    check("py_compile drain_netnew_reserves.py", True)
except Exception as e:
    check("py_compile drain_netnew_reserves.py", False, str(e))

# ---- 2. load + unit-test pure functions ----
spec = importlib.util.spec_from_file_location("drain", DRAIN)
drain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drain)

# regex sanity (the double-escape regression)
check("normalize_name collapses whitespace", drain.normalize_name("John   Smith") == "John Smith")
check("normalize_name rejects digits", drain.normalize_name("John Smith2") is None)
check("normalize_name rejects initials", drain.normalize_name("J. Smith") is None)
check("normalize_name rejects single token", drain.normalize_name("zrack") is None)
check("normalize_name accepts clean name", drain.normalize_name("Daniel Wahnich") == "Daniel Wahnich")

# email domain/local-part filters
for bad in ["foo@qq.com", "foo@126.com", "foo@google.com", "scott.zeitner@alaskaair.com",
            "x@example.com", "noreply@x.com", "user@macbook-pro",
            "x@privaterelay.appleid.com", "bot@profdrtan.com"]:
    check(f"is_valid_email blocks {bad}", not drain.is_valid_email(bad))
check("is_valid_email accepts gmail", drain.is_valid_email("daniel@gmail.com"))

# +tag stripping
check("strip_plus_alias strips +gh",
      drain.strip_plus_alias("tyson.silver+gh@gmail.com") == "tyson.silver@gmail.com")

# name recovery: first.last default (NOT reversed) + camelCase case-sensitive
check("recover first.last NOT reversed",
      drain.recover_name_from_email("zrack", "scott.zeitner@alaskaair.com") == "Scott Zeitner",
      f"got {drain.recover_name_from_email('zrack', 'scott.zeitner@alaskaair.com')!r}")
check("recover camelCase (original case)",
      drain.recover_name_from_email("maxheu", "johnDoe@gmail.com") == "John Doe",
      f"got {drain.recover_name_from_email('maxheu', 'johnDoe@gmail.com')!r}")
check("recover no-signal returns handle",
      drain.recover_name_from_email("trustdan", "trustdan@x.com") == "trustdan")
check("recover strips +tag before parsing",
      drain.recover_name_from_email("x", "john.doe+gh@gmail.com") == "John Doe")

# repo relevance (the opt75 garbage that slipped through pre-cycle-82)
check("repo filter rejects NextDayMoodPrediction",
      not drain.is_repo_relevant("Zane-Bjornerud/NextDayMoodPrediction_DataMiningTechniques_A1", ""))
check("repo filter rejects meow-meow-hood", not drain.is_repo_relevant("DaBestXD/meow-meow-hood", ""))
check("repo filter accepts gex-dashboard", drain.is_repo_relevant("Darthreign/gex-dashboard", ""))
check("repo filter accepts wheel-strategy", drain.is_repo_relevant("someone/wheel-strategy-options", ""))
# cycle 96 fixes — desc-aware + 3-segment recovery
check("recover 3-segment dotted (cycle 96)",
      drain.recover_name_from_email("camilleetienne92190-lgtm", "camille.etienne92190@gmail.com") == "Camille Etienne",
      f"got {drain.recover_name_from_email('camilleetienne92190-lgtm', 'camille.etienne92190@gmail.com')!r}")
check("recover _-separated (cycle 96)",
      drain.recover_name_from_email("prashsti29", "prashsti_sa@ce.iitr.ac.in") == "Prashsti Sa",
      f"got {drain.recover_name_from_email('prashsti29', 'prashsti_sa@ce.iitr.ac.in')!r}")
check("recover 2-segment + trailing digit (cycle 96)",
      drain.recover_name_from_email("louisvanlaer", "louis.vanlaer1@gmail.com") == "Louis Vanlaer",
      f"got {drain.recover_name_from_email('louisvanlaer', 'louis.vanlaer1@gmail.com')!r}")
check("is_repo_relevant accepts via description (cycle 96)",
      drain.is_repo_relevant("vibhastallapalli/black-scholes", "vtallapa@uwaterloo.ca", "Live Black-Scholes options pricing dashboard with real-time Greeks visualization"))
check("is_repo_relevant rejects unrelated desc (cycle 96)",
      not drain.is_repo_relevant("meow-meow-hood", "", "options pricing dashboard"))

# ---- 3. zero-write dry run against live DB (cap=0) ----
def db_count():
    d = subprocess.run(["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
                        "-d", "people_unified", "-t", "-A", "-c",
                        "SELECT count(*) FROM people.people WHERE source='options-scout';"],
                       capture_output=True, text=True, timeout=30)
    return d.stdout.strip()

reserves = [
    {"name": "Hermes Verifytest", "email": "hermes.verify.test1@protonmail.com",
     "repo": "x/options-wheel-strategy", "stars": 5},
    {"name": "Daniel Wahnich", "email": "cogitoergosum143@gmail.com",
     "repo": "manfromnowhere143/gex-engine", "stars": 3},
    {"name": "Garbage Person", "email": "garbage.person@gmail.com",
     "repo": "Zane-Bjornerud/NextDayMoodPrediction_DataMiningTechniques_A1", "stars": 1},
    {"name": "Qq User", "email": "qq.user@qq.com", "repo": "x/covered-call", "stars": 1},
    {"name": "zrack", "email": "scott.zeitner@alaskaair.com", "repo": "zrack/gex-terminal", "stars": 13},
]
fd, rpath = tempfile.mkstemp(prefix="verify-reserves-", suffix=".json")
with os.fdopen(fd, "w") as fh:
    json.dump(reserves, fh)
try:
    before = db_count()
    r = subprocess.run([sys.executable, DRAIN, rpath, "0"], capture_output=True, text=True, timeout=60)
    out = r.stdout
    after = db_count()
    check("dry-run exit 0", r.returncode == 0, r.stderr[:300])
    m = re.search(r"fresh=(\d+)", out)
    check("dry-run blocked-domain filter reduced candidates (fresh<=3)",
          bool(m) and int(m.group(1)) <= 3, out.strip())
    check("dry-run repo filter fired", "SKIP repo" in out and "NextDayMoodPrediction" in out)
    check("dry-run inserted nothing (cap=0)", "inserting=0" in out)
    check("DB count unchanged after dry run", before != "" and before == after,
          f"before={before!r} after={after!r}")
except Exception as e:
    check("dry-run (DB may be unavailable)", False, str(e))
finally:
    try:
        os.unlink(rpath)
    except OSError:
        pass

print()
if failures:
    print(f"VERIFY: {len(failures)} FAILURE(S): {failures}")
    sys.exit(1)
print("VERIFY: all checks passed (ad-hoc, not a suite)")
