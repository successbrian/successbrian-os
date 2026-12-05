# PDF Brochure / Document Extraction (curl + pdftotext)

When a conference or event has a downloadable PDF brochure (e.g. `/brochures/annual-wellness-summit.pdf`), extract full event details reliably without a browser by combining `curl` and `pdftotext`.

## Technique

```bash
# 1. Download the PDF (any User-Agent works — PDF URLs don't negotiate)
curl -sL -o /tmp/brochure.pdf "https://example.com/path/to/brochure.pdf"

# 2. Extract text (requires poppler-utils: apt install poppler-utils)
pdftotext /tmp/brochure.pdf /tmp/brochure.txt

# 3. Read the extracted text
wc -l /tmp/brochure.txt
head -200 /tmp/brochure.txt

# 4. Search for specific intel
grep -i "exhibitor\|sponsor\|keynote\|registration\|pricing" /tmp/brochure.txt
grep -iP "(July|August|September) [0-9]{1,2}" /tmp/brochure.txt
```

## Why This Works

Conference brochures are typically A4/letter PDFs with text content — not scanned images. `pdftotext` extracts the embedded text reliably. Even layout-heavy brochures produce readable linearized text.

## Confirmed Working Pattern

**IFEBP/Wellness Alliance Summit** (Jul 11, 2026):
- URL: `https://www.ifebp.org/docs/default-source/pdf/education---events/brochures/annual-wellness-summit.pdf`
- File size: 1.3MB
- Extracted: 1,117 lines of text
- Content: Full agenda, 5 keynote speakers, 20+ concurrent session speakers, pricing tiers, sponsorship levels, schedule, CE credit info
- Processing time: ~2 seconds total (curl + pdftotext)

## When to Use vs. Browser

| Tool | Use Case |
|------|----------|
| `curl + pdftotext` | Any page with a downloadable PDF brochure (NOT a rendered page — the PDF URL itself) |
| Browser / web_extract | PDF rendered as an HTML viewer (e.g. Google Docs viewer, browser PDF.js viewer) |

For PDFs rendered in a browser viewer (`viewer.html?file=...`), the JS viewer doesn't expose text to curl. Use the raw PDF URL if it can be found in the page source or link `href`.

## What to Extract

| Data Point | grep Pattern | Example |
|------------|-------------|---------|
| Dates | `[A-Z][a-z]+ [0-9]{1,2}[-,] 2026` | `July 28-30, 2026` |
| Venue | `(Grand|Convention|Center|Hyatt|Marriott|Hotel)` | `Grand Hyatt Nashville` |
| Pricing | `\$[0-9,]+` | `$1,395` |
| Keynote speakers | `KEYNOTE` + context lines | See transcript section |
| Exhibitor contact | `sales@\|exhibitor\|sponsor` | `sales@wellnessalliance.org` |
| MLM presence | `direct sell\|MLM\|network market\|Amway\|Herbalife\|...` | (should be empty for corporate events) |

## Pitfalls

- **Scanned-image PDFs** — Some brochures are scanned images (no embedded text). `pdftotext` produces empty or garbage output. Use `tesseract` (OCR) as fallback: `tesseract /tmp/brochure.pdf /tmp/brochure-ocr`
- **Encrypted PDFs** — Password-protected PDFs need the password. Accept failure and fall back to web search.
- **Large files** — Conference brochures can be 10-20MB with high-res images. `pdftotext` on 10MB still completes in <5s.
- **URL rot** — PDF URLs can change between brochure versions (e.g. from `/annual-wellness-summit-v2.pdf` to `/annual-wellness-summit-2026.pdf`). If a URL returns 404, search the conference site for the current brochure link.
