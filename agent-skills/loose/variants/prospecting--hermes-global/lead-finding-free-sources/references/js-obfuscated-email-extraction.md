# JS-Obfuscated Email Extraction (Confirmed Jul 7, 2026)

## Problem

Many Atlanta church/school pages are Squarespace/JS-rendered — `curl` returns the React shell with no visible content, no `<a href="mailto:">` anchors, no plaintext names. Standard HTML parsing and regex on stripped text produce zero results.

## Solution: `grep -oaP` on Raw HTML

Even JS-rendered pages can contain email addresses embedded in JavaScript variables, React hydration data, base64-encoded JSON, or other non-HTML contexts. The `grep -a` flag treats binary/encoded content as text, enabling email pattern matching across the entire raw response:

```bash
curl -s -A "Mozilla/5.0" -L "https://[target]/staff/" | grep -oaP '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}' | sort -u
```

### Flags Explained

| Flag | Purpose |
|------|---------|
| `-o` | Only print the matching portion (email address), not the surrounding line |
| `-a` | Process binary file as text. JS-rendered HTML often contains null bytes, UTF-16, or other binary data that causes grep to report "binary file matches" and stop. `-a` forces grep to scan through it. |
| `-P` | Perl-compatible regex (supports `\w`, `\s`, character classes with `+`) |

## Worked Example — St. Luke's Atlanta (Jul 7, 2026; verified Jul 12, 2026)

A curl of `stlukesatlanta.org/staff/` returned 62KB of JS shell with no visible staff content, no mailto links, no heading tags. Standard HTML-strip-and-regex produced zero lines. But `grep -oaP` extracted **24 real email addresses**:

```
aglover@stlukesatlanta.org
amelia@stlukesatlanta.org
bjemmott@stlukesatlanta.org
djalia@stlukesatlanta.org
johnstewartjr06@gmail.com        # personal Gmail
lennette@stlukesatlanta.org
mark@stlukesatlanta.org
matthew@stlukesatlanta.org
michael@stlukesatlanta.org
michelle@stlukesatlanta.org
mignon@stlukesatlanta.org
sherrysherrylea@gmail.com        # personal Gmail
swett@stlukesatlanta.org
taylor@stlukesatlanta.org
tori@stlukesatlanta.org
valerie@stlukesatlanta.org
```

These came from obfuscated hydration data (React Server Components chunks, JSON variables), not from visible HTML.

### ⚠️ URL Path Note (Jul 12, 2026)

The **working** path is `stlukesatlanta.org/staff/`. The alternate path `stlukesatlanta.org/about/clergy-staff/` returns a Next.js 404 (the site rebuilt with Next.js between Jul 7 and Jul 12). Always try `/staff/` first for St. Luke's. The emails found via `grep -oaP` come from the main site's React hydration data (all pages' content embedded in the JS bundle on every page load) — they are not guaranteed to be staff emails; some may be members, donors, or CMS users mentioned elsewhere on the site. Treat local-part names (michelle@, mark@, taylor@) as tentative and prioritize emails found with full names (aglover@).

## When to Use

After standard HTML extraction (`mailto:` regex, heading proximity matching) returns zero results, run `grep -oaP` on the raw HTML **before** declaring the source a 0% yield. Particularly useful for Atlanta metro where nearly all church and school directories are JS-rendered.

## Limitation

Grep extracts emails but NOT names. You get email local-parts as name proxies (e.g. "michelle@..." → first name "Michelle") but no last names or roles. Still useful — a first-name + email is a valid lead for targeting. For church staff, the email local part + "Staff at [Church]" is enough context for Oliabo engagement.
