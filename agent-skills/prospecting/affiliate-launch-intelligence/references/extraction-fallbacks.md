# Direct URL Extraction — Worked Recipe (OneManArmy case study)

Reusable recipe for researching a specific JVZoo/MunchEye/YouTube product launch end-to-end
without relying on the (often spam-polluted / search-only) default search backend.

## The four deterministic fetches

### 1. YouTube transcript (no browser)
```bash
pip install --break-system-packages youtube-transcript-api   # system Python needs the flag (PEP 668)
python3 - <<'PY'
from youtube_transcript_api import YouTubeTranscriptApi as A
api = A()
print("langs:", [(t.language_code, t.is_generated) for t in api.list("86kD0gAjNyo")])  # confirm first
print(" ".join(s.text for s in api.fetch("86kD0gAjNyo")))
PY
```
Auto-captions (`is_generated=True`) are perfectly usable for demo/review videos.

### 2. YouTube description (affiliate link + feature bullet list)
```bash
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
curl -sL -A "$UA" "https://www.youtube.com/watch?v=86kD0gAjNyo" \
  | grep -o '"shortDescription":"[^"]*"'
```
The description almost always contains the reviewer's affiliate link (`jvz1.com/c/AFFID/PRODID/`),
the feature bullets, and the OTO/funnel list — a free summary of the whole pitch.

### 3. Resolve the JVZoo affiliate link → real sales page URL
```bash
curl -sL -A "$UA" "https://jvz1.com/c/2914887/436743/" -o /tmp/p.html -w "FINAL=%{url_effective}\n"
# OneManArmy resolved to https://www.onemanarmy.net/special
```

### 4. MunchEye product page (structured facts)
Direct URL is `https://muncheye.com/<lowercase-slug>`:
```bash
curl -sL -A "$UA" "https://muncheye.com/onemanarmy" -o /tmp/me.html
```
Returns: Vendor, Product, Launch Date, Launch Time, Front-End Price, Commission %, JV Page URL,
Affiliate Network, Niche. (Slug is usually just the lowercase product name, spaces removed.)

## HTML→text + pricing/limit grep
```python
import re, html as H
def to_text(path):
    raw = open(path, encoding="utf-8", errors="ignore").read()
    raw = re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>', ' ', raw)
    raw = re.sub(r'(?is)<br\s*/?>', '\n', raw)
    raw = re.sub(r'(?is)</(p|div|h1|h2|h3|h4|li|tr|section)>', '\n', raw)
    raw = re.sub(r'(?s)<[^>]+>', ' ', raw)
    raw = H.unescape(raw)
    return re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t]+', ' ', raw))

lines = [l.strip() for l in to_text("/tmp/p.html").split("\n") if l.strip()]
for i, l in enumerate(lines):
    if re.search(r'\$\d|price|one-time|monthly|recurring|OTO|bundle|license|instance|unlimited|refund', l, re.I):
        print(f"[{i}] {l[:300]}")
```

## Reading a sales page for LIMITATIONS (the part the vendor won't spell out)
- The **FAQ** is the highest-signal section — it lists the real constraints as answers
  ("what happens after the complimentary access period? you bring your own key").
- **Tier wording** exposes caps: "5 instances" = the front-end is NOT unlimited; "resell 25 accounts" = account cap.
- **"1 month complimentary AI"** = per-token cost begins in month 2 (BYO OpenRouter/OpenAI/Anthropic key).
- **"$67/yr hosting after year 1" + "moving to monthly subscription"** = the "one-time" price is a launch promo.
- **Legal footer** ("not affiliated with the original maintainers", "hosts these open-source projects under license")
  = the vendor is a hosted wrapper, not the author of the underlying stack.

## OneManArmy worked example (2026-06-01 launch, findings verified from primary sources)
- **Vendor:** Rohit Shah (eng) + Todd Gross (marketing), BUILDRESULTTECH SERVICES LLP. MunchEye FE $67, 50% comm, JV page onemanarmy.net/partners.
- **What it is:** hosted dashboard wrapping Paperclip (CEO/planner) + OpenClaw (executor) + Hermes (memory) — the same open-source stack a self-hosted operator already runs natively.
- **FE $47** launch (MunchEye lists $67) one-time; OTOs: Pro (5 instances) $67, Personas $67, Agency Platinum $97, Reseller (25 accounts) $197, Bundle $397 (coupon OMABundle -$75); $67/yr hosting after year 1; going monthly.
- **Key limits found:** 1 month "complimentary" AI then per-token BYO key; instance/account caps; no raw DB, no custom pipelines ("NOT auto-magic between bots" per their own copy), no self-host, no custom fine-tuned models; vendor lock-in (business "memory" on their cloud).
- Full analysis + strategic angles live in `altair.second_brain` topic=`onemanarmy-competitive-analysis` (id 4238).

## Why direct fetch beats search here
- Full raw text (transcripts, pricing, FAQ) with zero summarization loss.
- Deterministic — no backend that might return noise or refuse to extract.
- Faster: 4 curl/python calls vs a search → click → scrape → re-scrape loop.
