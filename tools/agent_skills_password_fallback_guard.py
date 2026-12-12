#!/usr/bin/env python3
"""Guard: no password-valued env fallback literals in agent-skills.

B64 (2026-12-12, follow-up to improvement_log row 122 verdict partial):
B40-2b1 stripped 4 such literals, but salvaged imports reintroduced
PGPASSWORD/PG_PASS literal fallbacks. This scans agent-skills sources
for environ.get/getenv calls whose variable names a password
(PGPASSWORD, PG_PASS, DB_PASS, *_PASSWORD, *_PASS; PGPASSFILE is a
path and excluded) with a non-empty literal fallback. It reports
file + variable + count only, never the literal value.
Exit 0 and print AGENT_SKILLS_PASSWORD_FALLBACK_OK when clean.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "agent-skills"
PAT = re.compile(
    r"(?:environ\.get|getenv)\(\s*[\"']"
    r"([A-Za-z0-9_]*(?:PASSWORD|_PASS|PG_PASS)[A-Za-z0-9_]*)"
    r"[\"']\s*,\s*[\"'][^\"']+[\"']"
)


def main() -> int:
    hits = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix not in {".py", ".sh", ".md"}:
            continue
        text = path.read_text(errors="ignore")
        for var in PAT.findall(text):
            if var == "PGPASSFILE":
                continue
            hits.append((str(path.relative_to(ROOT.parent)), var))
    if hits:
        for rel, var in hits:
            print(f"PASSWORD_FALLBACK {rel} {var}")
        print(f"AGENT_SKILLS_PASSWORD_FALLBACK_FAIL hits={len(hits)}")
        return 1
    print("AGENT_SKILLS_PASSWORD_FALLBACK_OK hits=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
