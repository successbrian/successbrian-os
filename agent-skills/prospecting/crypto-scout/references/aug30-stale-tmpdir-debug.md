# Aug 30 Stale TMP_DIR Debug Session

## Problem
`crypto_scout_targeted_cycle.py` reported "OK (0 authors, 0 valid names)" for every repo — including bitcoinknots/bitcoin which should yield 1063 authors. No error messages, no indication of failure.

## Root Cause
When the script was killed mid-run (Ctrl-C or timeout kill), the parent `/tmp/cs_fresh_targeted` directory was left behind as an empty-but-existing directory. On the next run:

1. `os.makedirs(TMP_DIR, exist_ok=True)` succeeds without creating anything (directory already exists)
2. `clone_repo()` constructs per-repo path: `/tmp/cs_fresh_targeted/bitcoinknots_bitcoin`
3. `if os.path.exists(clone_path): shutil.rmtree(clone_path)` — but `clone_path` is a FILE inside the directory, not the directory itself. The empty parent dir still exists.
4. `git clone --quiet https://github.com/... /tmp/cs_fresh_targeted/bitcoinknots_bitcoin`
5. Git creates `/tmp/cs_fresh_targeted/` as a **file** (not directory) when the final path component's parent is a file, and succeeds with `returncode=0`
6. `git -C clone_path log` fails with "Not a directory" — caught by bare `except: return None`, returns None silently
7. The `None` return is reported as "0 authors, 0 valid names" — zero indication that anything went wrong

## Why It Was Hard to Diagnose
- `returncode=0` on git clone despite the failure
- Empty `stderr`
- `except: return None` swallows the real error
- The symptom (0 authors) matches legitimate empty-repo behavior

## Fix
Before running any cycle:
```bash
rm -rf /tmp/cs_fresh_targeted
```

## Debug Commands Used
```python
# Verified git clone behavior with stale parent dir
os.makedirs("/tmp/cs_fresh_targeted", exist_ok=True)  # succeeds
# If parent is left as a FILE instead of DIR:
os.path.exists("/tmp/cs_fresh_targeted")  # True (it's a file!)
os.path.isdir("/tmp/cs_fresh_targeted")   # False
# git clone into a file-path → creates a file at that path, succeeds
```

## Resolution
Clean slate + fresh run yielded:
- bitcoinknots/bitcoin: 1063 authors, 704 valid names (17.4s)
- Algorand/go-algorand: 74 authors, 64 valid names (7.9s)  
- hummingbot/hummingbot: 212 authors, 106 valid names (17.9s)
- 10/10 leads verified and inserted (DB 1769→1779)
