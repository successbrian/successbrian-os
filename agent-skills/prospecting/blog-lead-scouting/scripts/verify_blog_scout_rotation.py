#!/usr/bin/env python3
"""Verify blog_scout_personal_blogs.py term rotation + DB insert integrity.

Usage:
    python3 scripts/verify_blog_scout_rotation.py
"""
import ast
import importlib.util
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPT_PATH = SKILL_DIR / 'scripts' / 'blog_scout_personal_blogs.py'
REQUIRED_TERMS = [
    'mom blog', 'mommy blog', 'food blogger', 'recipe blog', 'fitness blog',
    'tech blog', 'coding blog', 'dev blog', 'photography blog', 'fashion blog',
    'book blog', 'parenting blog', 'diy blog', 'home decor blog', 'review blog',
    'niche site', 'affiliate blog', 'travel blogger', 'lifestyle blogger',
]


def main() -> int:
    src = SCRIPT_PATH.read_text()

    # 1) Syntax check
    try:
        ast.parse(src)
        print('SYNTAX: OK')
    except SyntaxError as e:
        print(f'SYNTAX: FAIL — {e}')
        return 1

    # 2) Required term presence in source
    missing = [t for t in REQUIRED_TERMS if t not in src]
    if missing:
        print(f'TERMS: FAIL — missing {missing}')
        return 1
    print(f'TERMS: OK — {len(REQUIRED_TERMS)} Round 5 terms present')

    # 3) DB insert pattern
    if 'created_date' not in src or 'now()' not in src:
        print('INSERT: FAIL — created_date/now() missing')
        return 1
    if 'RETURNING id' not in src:
        print('INSERT: FAIL — RETURNING id missing')
        return 1
    print('INSERT: created_date + RETURNING id present')

    # 4) Runtime SEARCH_QUERIES contains all required terms
    spec = importlib.util.spec_from_file_location('blog_scout_personal_blogs', SCRIPT_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    queries = getattr(mod, 'SEARCH_QUERIES', [])
    absent = [t for t in REQUIRED_TERMS if t not in queries]
    if absent:
        print(f'RUNTIME_SEARCH_QUERIES: FAIL — missing {absent}')
        return 1
    print(f'RUNTIME_SEARCH_QUERIES: OK — {len(queries)} total queries')

    print('VERIFICATION: PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
