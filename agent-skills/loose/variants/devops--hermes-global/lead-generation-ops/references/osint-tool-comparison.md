# OSINT Tool Comparison — Lead Generation Context

## Test Environment

- **Node:** Foxtrot4 (100.74.113.109) — DDR3, 7.6GB RAM
- **OS:** Ubuntu 6.8 kernel
- **Constraints:** No git, no sudo, no unzip, PEP 668 pip block
- **SSH access:** `sshpass -p "foxtrot4" ssh foxtrot4@100.74.113.109`

## Pitfall: `python3 -m ensurepip` Fails

On minimal Ubuntu installs (e.g. Foxtrot4), `python3 -m ensurepip --upgrade` returns:
```
/usr/bin/python3: No module named ensurepip
```
**Do NOT waste time here.** Always use the bootstrap script instead — it works even when ensurepip is absent.

## Installation Commands (Constrained Node)

```bash
# 1. Install sshpass on control node
sudo apt-get install -y sshpass

# 2. Add host key to known_hosts
ssh-keyscan -H 100.74.113.109 >> ~/.ssh/known_hosts

# 3. SSH and bootstrap pip
sshpass -p "foxtrot4" ssh foxtrot4@100.74.113.109 \
  "curl -sS https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py && \
   python3 /tmp/get-pip.py --user --break-system-packages"

# 4. Install Sherlock (no git needed — use zip)
sshpass -p "foxtrot4" ssh foxtrot4@100.74.113.109 \
  "export PATH=\$HOME/.local/bin:\$PATH && \
   wget -q https://github.com/sherlock-project/sherlock/archive/refs/heads/master.zip -O /tmp/sherlock.zip && \
   python3 -c \"import zipfile; zipfile.ZipFile('/tmp/sherlock.zip').extractall('/tmp')\" && \
   mv /tmp/sherlock-master /tmp/sherlock && \
   cd /tmp/sherlock && \
   pip install --user --break-system-packages -e ."

# 5. Install Maigret + Holehe
sshpass -p "foxtrot4" ssh foxtrot4@100.74.113.109 \
  "export PATH=\$HOME/.local/bin:\$PATH && \
   pip install --user --break-system-packages maigret holehe"
```

## Tool Benchmarks

### Sherlock 0.16.1

- **Sites checked:** ~400
- **Output formats:** CSV, XLSX, JSON, TXT, console print
- **Typical speed:** 20s per username (with --timeout 10)
- **Test result (drmarkhyman):** 12 results in 20s
  - Platforms found: Bluesky, Clubhouse, Linktree, Medium, Smule, Substack, TikTok, Telegram, WordPress, YouTube, Pinterest, Threads
- **Key flags:**
  - `--print-found` — only shows hits (reduces noise)
  - `--timeout 10` — avoids hanging on slow sites
  - `--output /tmp/results.csv` — CSV export for pipeline ingestion
  - `--csv` / `--xlsx` / `--json` — structured output

### Maigret 0.6.1

- **Sites checked:** 509
- **Output formats:** JSON, HTML, console
- **Typical speed:** 22s per username
- **Test result (drmarkhyman):** 17 accounts + bio/location extraction
  - Found all 12 Sherlock results + 5 more niche sites
  - Extracted countries (ru, de) and interest tags (social, blog, messaging, video, writing, links, photo, finance, fintech, crypto, nft, hobby, gaming, news, anime)
- **Key flags:**
  - `--timeout 10` — request timeout per site
  - `--retries 1` — one retry on failure
  - `--print-errors` — debug access denied / rate limiting
  - `--print-not-found` — show every checked site (noisy, debug only)
  - `-J simple` — simple JSON output
- **Note:** Maigret uses `-J` for JSON _type_ (not file path), unlike Sherlock

### Holehe 1.61

- **Sites checked:** 121 platforms
- **Typical speed:** 10s per email
- **Output:** Console — `[+] Email used`, `[-] Email not used`, `[x] Rate limit`
- **Key flags:**
  - `--only-used` — only show positive results (recommended)
  - Default output includes tool credits in final line — trim with `head` if piping

## When to Use Which

| Scenario | Tool |
|----------|------|
| First pass — quick username check | Sherlock (faster, simpler) |
| Deep recon — need bio/location/contacts | Maigret (509 sites, extracts text) |
| Email verification before reaching out | Holehe |
| You only have a username and want social profile mapping | Sherlock → Maigret |
| You have an email and want to verify it | Holehe |
| Bulk lead research (batch mode) | Maigret with folderoutput |
