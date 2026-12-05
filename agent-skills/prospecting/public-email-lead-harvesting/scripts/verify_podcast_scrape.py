#!/usr/bin/env python3
"""Ad-hoc verification for general_scout_podcast_scrape_0821.py after a TERMS rotation edit.
Run BEFORE launching the full scrape. Checks: module compiles/imports, TERMS is a non-empty
list of unique non-empty strings, RSS owner-email parser works, platform-email filter rejects
hosting domains, live iTunes search reachable. NOT a test suite — a focused pre-flight probe.

Usage: python3 verify_podcast_scrape.py [path-to-scrape-script]
"""
import importlib.util
import sys

PATH = sys.argv[1] if len(sys.argv) > 1 else \
    "/home/successbrian/.hermes/profiles/altair/scripts/general_scout_podcast_scrape_0821.py"

spec = importlib.util.spec_from_file_location("gs", PATH)
gs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gs)  # raises on syntax error

assert isinstance(gs.TERMS, list) and len(gs.TERMS) >= 20, f"TERMS bad: {len(gs.TERMS)}"
assert all(isinstance(t, str) and t.strip() for t in gs.TERMS), "non-string/empty term"
assert len(set(gs.TERMS)) == len(gs.TERMS), "duplicate terms"
print(f"OK  TERMS: {len(gs.TERMS)} unique niche strings")

sample = """<?xml version="1.0"?>
<rss xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"><channel>
<itunes:owner><itunes:name>Jane Doe</itunes:name><itunes:email>jane@doeclinic.com</itunes:email></itunes:owner>
</channel></rss>"""
email, name = gs.extract_email_and_name(sample)
assert email == "jane@doeclinic.com", f"email parse failed: {email}"
assert name == "Jane Doe", f"name parse failed: {name}"
print(f"OK  extract_email_and_name: {name} <{email}>")

bad = sample.replace("jane@doeclinic.com", "jane@buzzsprout.com")
assert gs.extract_email_and_name(bad)[0] is None, "platform filter failed"
print("OK  platform-email filter rejects @buzzsprout")

res = gs.itunes_search(gs.TERMS[0], limit=3)
assert isinstance(res, list) and len(res) > 0 and any(r["feedUrl"] for r in res), \
    "itunes search returned no feeds"
print(f"OK  itunes_search live ('{gs.TERMS[0]}'): {len(res)} results, feedUrls present")

print("\nAD-HOC VERIFICATION PASSED (not a test suite)")
