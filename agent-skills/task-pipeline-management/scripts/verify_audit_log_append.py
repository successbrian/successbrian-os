#!/usr/bin/env python3
"""Verify an exact append to an accumulating audit log."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def parse_lines(value: str) -> list[str]:
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise argparse.ArgumentTypeError(f"invalid JSON array: {exc}") from exc
    if not isinstance(parsed, list) or not parsed or not all(isinstance(line, str) for line in parsed):
        raise argparse.ArgumentTypeError("expected a non-empty JSON array of strings")
    return parsed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--log", required=True, type=Path)
    parser.add_argument("--previous-lines-json", required=True, type=parse_lines)
    parser.add_argument("--final-lines-json", required=True, type=parse_lines)
    args = parser.parse_args()

    text = args.log.read_text()
    lines = text.splitlines()
    previous = args.previous_lines_json
    expected_final = args.final_lines_json

    if lines[-(len(previous) + len(expected_final)) : -len(expected_final)] != previous:
        raise SystemExit("FAIL: preceding audit block changed")
    if lines[-len(expected_final) :] != expected_final:
        raise SystemExit("FAIL: final audit block is missing or malformed")
    if not text.endswith("\n"):
        raise SystemExit("FAIL: log does not end with a newline")

    print("audit_log_append_verification=PASS")
    print(f"verified_path={args.log.resolve()}")
    print(f"verified_final_lines={len(expected_final)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
