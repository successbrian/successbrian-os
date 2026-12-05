# Healthgrades Directory Crawling (Aug 26, 2026)

## Discovery

Healthgrades directory LISTING pages can be mined for individual provider profile URLs —
contrary to the Aug 25 finding that "directory pages are 2.2MB JS shells with 0 URLs."

## What Works

**Clovis chiropractor directory page:**
```
https://www.healthgrades.com/chiropractic-directory/ca-california/clovis
```
- Page size: ~2.2MB
- `href="(/providers/[^"]+)"` regex extracts 102 href matches → 57 unique profile URLs
- Each profile URL serves static HTML with JSON-LD `telephone` field

**Directory → profile extraction pattern:**
```python
html = curl_url("https://www.healthgrades.com/chiropractic-directory/ca-california/clovis")
urls = list(dict.fromkeys(re.findall(r'href="(/providers/[^"]+)"', html)))
# 57 unique URLs
for url in urls[:20]:
    profile = curl_url("https://www.healthgrades.com" + url)
    phones = extract_phones(profile)  # JSON-LD "telephone" field
    names = re.findall(r'<h1[^>]*>([^<]+)</h1>', profile)
```

**Providers found from Clovis chiropractor directory (Aug 26):**
- Dr. Jeffrey Stoltenberg, DC — 559-435-2225
- Dr. Sharon Lark, DC — 661-432-2859
- Dr. Alexandra Debenedetto, DC — 559-326-0546
- Dr. Michael Davis, DC — 559-325-5700
- Dr. Thomas Henrique, DC — 559-297-4000
- Dr. Andrew Haug, DC — 630-948-4222 (listed Clovis 93612 phone)
- Dr. Kenneth Smith Jr, DC — 559-299-2896

## Web_Search Snippet Pattern

web_search TOOL snippets from Healthgrades contain phone numbers DIRECTLY:
```
Fresno "chiropractor" "DC" site:healthgrades.com -wikipedia
→ snippet shows: "Dr. Kirk Zenimura, DC. ... (559) 438-4141"
```

No curl needed for snippet-level extraction. Curl individual profiles only for email/occupation enrichment.

## Phone Validation

Fresno/Clovis/Hanford/Visalia/Madera/Tulare area code = 559.
Filter to 559 only — any other area code is noise from JS-rendered form placeholders.

## Cities to Crawl

| City | Chiropractor Directory | Dentist Directory | Optometrist Directory |
|------|----------------------|-------------------|----------------------|
| Fresno | ✅ | ✅ | ✅ |
| Clovis | ✅ (57 providers) | ✅ | ✅ |
| Visalia | ✅ | ✅ | ✅ |
| Hanford | ✅ | ✅ | ✅ |
| Madera | ✅ | ✅ | ✅ |
| Tulare | ✅ | ✅ | ✅ |
