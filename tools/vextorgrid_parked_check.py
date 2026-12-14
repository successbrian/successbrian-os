#!/usr/bin/env python3
"""VextorGrid parked-dormancy watch (QA 745, re-aimed cycle #2327).

B50 (2026-12-11) recorded vextorgrid.com as parked/dormant pending
Brian's deployment information: "until then no cycle re-litigates the
parked domain." QA 745 still asserted the app is served, so it sat
permanently red and re-litigated dormancy every daily run.

This check passes while the domain stays parked, and goes red on the
two changes that matter:
  - UNPARKED: the app (or any non-parking page) is served again
    -> an unpark trigger fired; review, do not assume.
  - GONE: www does not answer at all -> possible expiry/loss.
"""
import sys
import urllib.request

URL = "https://www.vextorgrid.com/"
PARKED_MARKERS = ("parity.domains", "parkingpage")
APP_MARKER = "Power Your Grid"


def classify(body: str | None) -> str:
    if body is None:
        return "VEXTORGRID_GONE"
    if APP_MARKER in body:
        return "VEXTORGRID_UNPARKED_APP_SERVED"
    if any(m in body for m in PARKED_MARKERS):
        return "VEXTORGRID_PARKED_OK"
    return "VEXTORGRID_UNPARKED_UNKNOWN_PAGE"


def selftest() -> int:
    cases = [
        (None, "VEXTORGRID_GONE"),
        ("<h1>Power Your Grid</h1>", "VEXTORGRID_UNPARKED_APP_SERVED"),
        ('<script src="https://parity.domains/js/x.js">', "VEXTORGRID_PARKED_OK"),
        ("utm_campaign=nc_market parkingpage", "VEXTORGRID_PARKED_OK"),
        ("<html>hello</html>", "VEXTORGRID_UNPARKED_UNKNOWN_PAGE"),
        # App marker wins even if parking strings linger in the page.
        ("Power Your Grid parity.domains", "VEXTORGRID_UNPARKED_APP_SERVED"),
    ]
    for body, want in cases:
        got = classify(body)
        if got != want:
            print(f"SELFTEST FAIL want={want} got={got} body={body!r}")
            return 1
    print("SELFTEST OK")
    return 0


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "sbos-qa/745"})
        with urllib.request.urlopen(req, timeout=15) as r:
            body = r.read(200_000).decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001 - any fetch failure = GONE signal
        print(f"VEXTORGRID_GONE fetch_error={type(e).__name__}: {e}")
        return 1
    verdict = classify(body)
    print(verdict)
    return 0 if verdict == "VEXTORGRID_PARKED_OK" else 1


if __name__ == "__main__":
    sys.exit(main())
