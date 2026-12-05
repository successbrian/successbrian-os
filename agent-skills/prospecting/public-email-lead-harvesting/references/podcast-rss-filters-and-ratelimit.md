# Podcast RSS — concrete filters + iTunes rate-limit pattern (0825)

Copy-paste source for the next dated copy of `general_scout_podcast_scrape_*.py`.
Full working script: `~/.hermes/profiles/altair/scripts/general_scout_podcast_scrape_0825.py`.

## iTunes rate-limit + backoff (fixes 403/429 on multi-term runs)

```python
def fetch(url, timeout=18):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode('utf-8', 'replace')

def fetch_itunes(url, tries=4):
    import time
    for i in range(tries):
        try:
            return fetch(url)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))  # 2s, 4s, 6s
```
Use `ThreadPoolExecutor(max_workers=4)` for the iTunes dispatch (12 workers → ~half 403/429).
RSS feed fetches are not rate-limited the same way; they can stay higher-parallel.

## Extended ROLE_RE (role/generic emails — NOT personal)

```python
ROLE_RE = re.compile(
    r'^(noreply|no-reply|admin|info|contact|hello|support|sales|hosts|team|itunes'
    r'|feed|podcast|feeds|pr|press|publisher|counsel|media|marketing|hr|careers|jobs'
    r'|billing|accounting|office|general|reception|frontdesk|podcasts|mail|website'
    r'|webmaster|editor|listener|questions|bookings|booking|inquiries|inquiry|enquiries|enquiry'
    r'|social|socialmedia|content|cogeditorial|falecom|instagram|media)',
    re.I)
```
The `social|socialmedia|content|cogeditorial|falecom|instagram` entries were the 0825 additions
(the old list let `social@`, `content@`, `socialmedia@`, `cogeditorial@`, `falecom@`,
`instagram@` through as "personal").

## Word-bounded BRAND_WORD_RE (rejects brand names without killing real surnames)

```python
BRAND_WORD_RE = re.compile(
    r'\b(aesthetics|contractor|equity|angels|optics|piloto|surgery|plastic|postpartum'
    r'|prenatal|millennial|chaos|pathway|courtroom|customs|delivered|criminal|obgyn'
    r'|midwife|hunting|acting|crime|flight|pump|vortex|serengeti|celebrity|moose|naked'
    r'|trichos|lvcp|aneu|asap|enso|evolution|private|tiny|balancing|concealed|living'
    r'|learning|going|begginers|curso|tank|seamon|sass|morning|mouth|notes|property'
    r'|attorney|guide|shop|team|pod|show|talk|radio)\b',
    re.I)
```
Apply in `is_ok_name()` AFTER `BAD_NAME_RE`. **Word boundaries are the whole point** — a bare
`shop` substring would reject the surname "Bishop". Deliberately NOT included: words that are
real surnames (`way`, `back`, `law`, `court`, `hunt`, `rock`, `heart`, `house`, `note`, `blue`,
`true`, `tea`, `med`, `alpha`, `martin`, `keegan`, `basch`, `barrett`). Those slip through and
are caught by post-insert cleanup instead.

## clean_name + candidate priority (unchanged from 0824d)

Candidate priority `itunes:owner > managingEditor > author > webMaster`; apply junk filter to
EACH candidate and take the first non-junk. Name = `itunes:owner` name if valid, else
`clean_name(managingEditor/author)` if valid, else `clean_name(artistName)` (last resort —
this is the fallback that pollutes ~28% on brand-heavy terms, hence BRAND_WORD_RE).

## Verification probe (runs in <1s, no network/DB)

After editing any filter, sanity-check empirically before a live scrape:
- `ROLE_RE.search(local)` is True for `social@`, `content@`, `socialmedia@`, `falecom@`,
  `instagram@`; False for `tracy@`, `yalehauptman@`, `mikekneuer@`.
- `is_ok_name()` rejects `Pump Court`, `Vortex Optics`, `Serengeti Angels`, `Top Contractor`,
  `MINT Aesthetics`; accepts `Tracy Jepson`, `Sanjay Bhojraj`, `Robert Bishop`.
- `BRAND_WORD_RE.search("Bishop")` is False (word-boundary safety).
