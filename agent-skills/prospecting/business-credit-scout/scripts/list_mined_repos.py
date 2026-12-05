#!/usr/bin/env python3
"""Ground-truth repo dedup for the business-credit scout.

Lists every repo already in any bank's `BANK = [...]` clone list, or checks
candidate repo names against that set before a new bank is built.

Usage:
  python3 list_mined_repos.py                     # print all mined repos (one per line)
  python3 list_mined_repos.py owner/repo ...      # report ALREADY-MINED vs NEW for each

Why this exists: cycle-reference "next candidates" notes go stale (the bank #22 note
listed firefly-iii/kimai/grocy/mautic/twenty/cal.com/documenso/invoiceninja as
"not-yet-mined" when all were already mined in banks #3/#5/#8/#9/#10/#13/#14).
The actual `BANK = [...]` lists across all `credit_scout_github_bank*.py` scripts are
the only reliable ground truth. Run this before finalizing any new bank.
"""
import re, glob, os, sys

SKILL_DIR = os.path.dirname(os.path.abspath(__file__))


def mined_repos():
    """Return {repo: [bank, ...]} for every repo in any bank's clone list."""
    mined = {}
    for f in sorted(glob.glob(os.path.join(SKILL_DIR, "credit_scout_github_bank*.py")) +
                    glob.glob(os.path.join(SKILL_DIR, "credit_scout_fresh*.py"))):
        txt = open(f).read()
        m = re.search(r'BANK\s*=\s*\[(.*?)\]', txt, re.DOTALL)
        if not m:
            continue
        fname = os.path.basename(f)
        # Extract bank identifier from filename (handles both naming patterns)
        bank = fname.replace("credit_scout_github_", "").replace("credit_scout_fresh_", "").replace(".py", "")
        for r in re.findall(r'"([A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+)"', m.group(1)):
            mined.setdefault(r, []).append(bank)
    return mined


def main():
    mined = mined_repos()
    args = sys.argv[1:]
    if not args:
        for r in sorted(mined):
            print(r)
        n_banks = len({b for v in mined.values() for b in v})
        print(f"\n{len(mined)} repos mined across {n_banks} banks", file=sys.stderr)
        return
    for cand in args:
        if cand in mined:
            print(f"ALREADY-MINED  {cand}  ({','.join(mined[cand])})")
        else:
            print(f"NEW            {cand}")


if __name__ == "__main__":
    main()
