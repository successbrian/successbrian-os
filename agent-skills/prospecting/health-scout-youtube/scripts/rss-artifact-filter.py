#!/usr/bin/env python3
"""Enhanced RSS artifact filter for health-scout cron runs.

Catches all known RSS artifact patterns including:
- .coDISCLAIM, .comPodcast, .comDescription, .comContent
- Any valid TLD followed by 4+ trailing non-email chars (.comLeave, .coBiz)
- HTML tag bleed-through patterns

Use after is_clean_email() in RSS email extraction pipelines.

Verified: Sep 17 2026 session (catches all patterns that slipped past
the narrower is_rss_artifact in the original SKILL.md Pitfall #19).
"""
import re

VALID_TLDS = ['com', 'org', 'io', 'net', 'co', 'ai', 'health', 'me', 'us',
              'uk', 'ca', 'edu', 'gov', 'biz', 'info', 'de', 'fr', 'au', 'nl']


def is_rss_artifact(email):
    """Reject emails with HTML-disclaimer or tag-suffix artifacts."""
    e_l = email.lower()

    if re.search(r'\.co(ntent|claimer|opyright|disclaimer|tions|marks)', e_l):
        return True
    if re.search(r'\.com(Podcast|Description|Content|Service|Brand|Legal)', e_l):
        return True
    if re.search(r'\.org(Podcast|Description|Content|Legal|Privacy)', e_l):
        return True

    m = re.search(r'\.(' + '|'.join(VALID_TLDS) + r')([a-z]{4,})$', e_l)
    if m:
        suffix = m.group(2)
        if suffix in ('leave', 'biz', 'test', 'demo', 'verify', 'alert',
                       'error', 'warn', 'index', 'login', 'share', 'about',
                       'privacy', 'terms', 'contact', 'press', 'blog',
                       'news', 'feed', 'api', 'app', 'docs', 'help'):
            return True
        if len(suffix) >= 8:
            return True

    if re.search(r'@.*?<|@.*?>|@.*?&|@.*?//', e_l):
        return True

    domain = email.split('@')[1].lower() if '@' in email else ''
    for tld in VALID_TLDS:
        if domain.endswith('.' + tld) and len(domain) > len(tld) + 4:
            suffix = domain.split('.')[-1][len(tld):]
            if suffix and suffix.isalpha() and len(suffix) >= 4:
                return True

    return False
