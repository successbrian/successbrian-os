#!/usr/bin/env python3
"""Guard: no env fallback literals in tracked agent-skills .py files.

B64 (2026-12-12): password-valued fallbacks reintroduced by salvaged
imports. B65 (2026-12-12, follow-up to improvement_log row 123):
benign fallbacks also returned (37 in 12 tracked files), including a
credential-class ANYTHING_KEY literal the password-only pattern
missed. Scope is now every variable, in git-tracked agent-skills
.py files only (what the public push can carry; untracked salvage
and .md examples are out of scope). Reports file + variable only,
never the literal value.
Exit 0 and print AGENT_SKILLS_PASSWORD_FALLBACK_OK when clean.
"""
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
PAT = re.compile(
    r"(?:environ\.get|getenv)\(\s*[\"']"
    r"([A-Za-z0-9_]+)"
    r"[\"']\s*,\s*[\"'][^\"']+[\"']"
)


def selftest() -> int:
    bad = "x = os.environ.get('ANYTHING_KEY', 'literal')"
    good = "x = os.environ.get('ANYTHING_KEY')"
    empty = "x = os.environ.get('PGHOST', '')"
    assert PAT.findall(bad) == ["ANYTHING_KEY"], PAT.findall(bad)
    assert PAT.findall(good) == []
    assert PAT.findall(empty) == []
    print("AGENT_SKILLS_FALLBACK_GUARD_SELFTEST_OK")
    return 0


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    tracked = subprocess.check_output(
        ["git", "ls-files", "agent-skills"], cwd=REPO, text=True
    ).splitlines()
    hits = []
    for rel in tracked:
        if not rel.endswith(".py"):
            continue
        text = (REPO / rel).read_text(errors="ignore")
        for var in PAT.findall(text):
            hits.append((rel, var))
    if hits:
        for rel, var in hits:
            print(f"ENV_FALLBACK {rel} {var}")
        print(f"AGENT_SKILLS_PASSWORD_FALLBACK_FAIL hits={len(hits)}")
        return 1
    print("AGENT_SKILLS_PASSWORD_FALLBACK_OK hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
