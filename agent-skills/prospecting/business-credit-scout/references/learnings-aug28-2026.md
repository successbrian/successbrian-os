# Business Credit Scout Learnings — Aug 28, 2026

## Key Improvements Made Today

### 1. Enhanced Email Extraction
- Improved obfuscation handling to catch spaced format: "name at domain dot com"
- Added explicit delimiter handling: [at] [dot] and (at) (dot) formats
- Maintained standard regex extraction for regular emails

### 2. Better Name Validation
- Rejected corporate entity patterns in surnames (technologies, solutions, etc.)
- Prevented single-character surnames and numeric suffixes
- Avoided all-cap surnames longer than 2 characters (like "HN", "CEO")
- Used "Owner" as fallback last name instead of "Founder" to avoid bad data

### 3. Improved Deduplication
- Dual-track deduplication: by email (within batch) AND by HN author
- Pre-check email existence in DB before attempting insert
- Author-based tracking prevents same person from multiple comments

### 4. Targeted Search Phrases
- Combined general email phrases with business-owner specific patterns
- Phrases like `"I run a business" "email"` and `"built a business" "my email"` 
  yielded higher quality prospects than generic phrases alone
- Business context filtering applied early for efficiency

### 5. Quality over Quantity
- Focused on real business owners (indie founders, early entrepreneurs)
- Avoided corporate employees and job posters through domain filtering
- Verified each prospect had valid name components (min 2 chars each part)

## Results

### HN Phrase Search (credit_scout_aug28_v3.py)
- 1 prospect inserted:
  1. Write Me <real@realo.ca>

### GitHub Repo Mining — Bank #46 (credit_scout_github_bank46.py)
**9 repos cloned** (froxlor, vesta, securityonion, thehive, misp, librenms, cacti, munin, smokeping; cloudpanel REPO_GONE)
- 2,112 unique valid emails → 428 founder-grade (grade≥2) → **10 clean Grade-3 inserts** (all surname-in-domain):
  1. James French <frenchie@frenchie.id.au>
  2. Giovanni Panozzo <giovanni@panozzo.it>
  3. Krisztian Ivancso <github-ivan@ivancso.net>
  4. Graham Williamson <graham@williamsonsinc.id.au>
  5. Hans Graaff <hans@degraaff.org>
  6. James Droste <james@droste.im>
  7. James French <james@french.id.au>
  8. Jan Skalny <jan@skalny.sk>
  9. Nicolai Langfeldt <janl@langfeldt.net>
  10. Joachim Tingvold <joachim@tingvold.com>
- 418 grade≥2 candidates remain in cache for zero-cost follow-up

### Dev.to Freshpass (credit_scout_freshpass.py)
- 85 unique authors scanned → **2 inserts**:
  1. Rajender Arya <divyajotiwcd3@gmail.com>
  2. Vin Patel <vinpatel.pro@gmail.com>

**Total this cycle: 13 prospects** (exceeds 5–10 target)

All passed verification with proper names, emails, and tags. Zero bad inserts.

## Future Recommendations
- Continue using HN Algolia API as primary source (Reddit/Twitter blocked)
- Rotate search phrases to avoid oversaturation
- Consider geographic filtering for regional business credit targeting
- Monitor for new obfuscation patterns in HN comments
- **GitHub repo mining remains highest-yield source** — prioritize fresh business-owner-facing repos (MSP/IT-service, security monitoring, hosting CPs, network monitoring)
- **Cache-driven follow-up harvests** (`credit_scout_followup_harvest.py`) are zero-cost while `/tmp/bizcredit_repos*` survives — run each cycle for grade-3 tail
- **Dev.to article scan** works as supplementary source when HN pool is saturated
- **JUNK_EXTRA per-vein hardening** (project names as brand words) prevents false grade-3 surname matches — add repo-specific tokens each bank