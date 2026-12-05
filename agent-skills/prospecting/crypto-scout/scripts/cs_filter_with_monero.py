#!/usr/bin/env python3
"""Crypto-scout filter cycle96 — bnb-bsc + 0x + safe-contracts + rippled +
radix-scrypto + hedera-services + aptos-core + monero.

Same logic as cs_filter_cycle90.py; this adds the monero author dump to the
repos list (cycle95+). All other behavior (NFKD + SKIP_NAMES on final name,
CORP blocklist, ProtonMail single-char exception) is identical to
scripts/cs_filter_cycle90.py.

Usage:
  python3 /tmp/cs_filter_with_monero.py > /tmp/cs_fresh_cycle96.txt
  (Requires /tmp/cs_emails.txt and /tmp/cs_names.txt to be pre-regenerated
   from live DB — see SKILL.md cross-source dedup pitfall.)
"""
import re, unicodedata, os
from collections import defaultdict

PERSONAL = (
    'gmail.com', 'outlook.com', 'hotmail.com', 'protonmail.com', 'proton.me',
    'pm.me', 'protonmail.ch', 'hey.com', 'fastmail.com', 'fastmail.fm',
    'icloud.com', 'live.com', 'yahoo.com', 'yahoo.ca', 'yahoo.es', 'googlemail.com',
    'tutanota.com', 'tutamail.com', 'tuta.io', 'keemail.me', 'cock.li',
    'riseup.net', 'disroot.org', 'zoho.com', 'mail.com', 'aol.com', 'me.com',
    'mac.com', 'live.ca',
)

CORP = (
    'users.noreply.github.com', 'noreply.github.com',
    'aptoslabs.com', 'calibra.com', 'diem.com', 'fb.com', 'meta.com',
    'seinetwork.io', 'seilabs.com', 'sei.io', 'interchain.io', 'tendermint.com',
    'lyft.com', 'bytedance.com', 'google.com', 'microsoft.com', 'amazon.com',
    'github.com', 'gitlab.com', 'hashgraph.com', 'hedera.com', 'swirlds.com',
    'flowfoundation.org', 'onflow.org', 'dapperlabs.com', 'stacks.org',
    'trustmachines.co', 'celestia.org', 'cosmoslabs.io', 'consensys.net',
    'ethereum.org', 'eigenlayer.xyz', 'a16z.com', 'paradigm.xyz',
    'safe.global', 'gnosis.io', 'gnosis.pm', '0x.org', '0xproject.com',
    'bnbchain.org', 'binance.com', 'binance.org', 'ripple.com', 'xrpl.org',
    'rdx.works', 'radixdlt.com', 'radixpublishing.com', 'limechain.tech',
    'swirldslabs.com', 'dfinity.org', 'casper.network', 'casperlabs.io',
    'tezos.com', 'nomadic-labs.com', 'functori.com',
    'oplabs.co', 'novonetwork.com', 'move.bit',
)

PSEUDO_WORDS = (
    'bitcoin', 'hodl', 'hodler', 'satoshi', 'moon', 'crypto', 'defi', 'blockchain',
    'wallet', 'token', 'coin', 'dex', 'nft', '0x', 'bot', 'admin', 'system', 'user',
    'test', 'dev', 'maintainer', 'service', 'account', 'anonymous', 'anon',
)

def norm(s):
    s = s.lower().strip()
    s = unicodedata.normalize('NFKD', s)
    s = s.encode('ascii', 'ignore').decode('ascii')
    s = re.sub(r"[^a-z0-9 ]", '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

# Skip list — see SKILL.md "Email-reconstructed pseudonyms bypass SKIP_NAMES"
# and "Title-case pseudonyms bypass parse_name" pitfalls. Add to this set when
# new cycles surface consistent false positives.
SKIP_NAMES = set(norm(x) for x in [
    'idea sermons', 'just it', 'kourin code', 'mask weller', 'miki noir',
    'sad pencil', 'hteev oli', 'quest henkart', 'harbin kyang', 'yl way',
    'busy code', 'unlock liberty', 'ivan ivanov', 'tung leo',
    'chinmay chaudhari', 'blas irizar', 'metajack libra', 'spectrum lumiere',
    'monte carlo', 'freezy gem', 'davidwong crypto', 'yuan xy', 'yuan yu',
    'sora akatsuki', 'parker place', 'nurullah kuru', 'sadana ramik',
    'rasa welcher', 'matthieu vachon', 'abu khan', 'kendra sevilla',
    'afounso souza', 'otc group', 'scott wild', 'ken liao',
    'matteo almanza', 'fangyu gai', 'cirrus gai', 'ikko ashimine',
    'iker prantl', 'gideon kaplan',
    'james niken', 'zhanrnl github',
    'chris ziogas', 'nishant das', 'mikhail mikheev', 'andrii dragnea',
    'andrei dragnea',
    # cycle96 additions (none new this cycle, all carryover)
])

def split_name_email(line):
    line = line.strip()
    if not line:
        return None, None
    m = re.match(r'^(.*?)\s*<([^>]+)>$', line)
    if not m:
        return None, None
    return m.group(1).strip(), m.group(2).strip().lower()

def parse_name(raw_name, email):
    """Returns (first, last) or None. Always checks SKIP_NAMES on final name."""
    if not raw_name:
        return None
    raw_name = raw_name.strip()
    m = re.match(r'^(\S+)\s+\((.+)\)$', raw_name)  # handle (Real Name) format
    if m:
        raw_name = m.group(2).strip()
    raw_name = raw_name.strip('"\'()[]')
    parts = raw_name.split()
    first = last = None

    if len(parts) == 1:
        token = parts[0]
        if token.islower() and token.isascii():  # git handle → reconstruct from email
            local = email.split('@')[0]
            local = re.sub(r'[._\-+]', ' ', local)
            words = [w for w in local.split() if len(w) >= 2 and w.isalpha()]
            if len(words) >= 2:
                first = words[0].capitalize()
                last = words[-1].capitalize()
                if first.lower() == last.lower():
                    return None
        if first is None:
            return None
    elif len(parts) == 2:
        first, last = parts[0], parts[1]
    elif len(parts) > 2:
        first, last = parts[0], parts[-1]
    else:
        return None

    if not first or not last:
        return None

    # FIXED: NFKD before ASCII — preserves letter identity (Ö → O, not dropped)
    first_ascii = unicodedata.normalize('NFKD', first).encode('ascii', 'ignore').decode('ascii')
    last_ascii = unicodedata.normalize('NFKD', last).encode('ascii', 'ignore').decode('ascii')
    if not first_ascii or not last_ascii:
        return None

    first = first_ascii
    last = last_ascii

    is_proton = '@protonmail' in email or '@pm.me' in email or '@proton.me' in email
    min_len = 1 if is_proton else 2
    if len(first) < min_len or len(last) < min_len:
        return None
    if not first.isalpha() or not last.isalpha():
        return None

    first = first.capitalize()
    last = last.capitalize()
    combined = norm(f"{first} {last}")

    # FIXED cycle90: check SKIP_NAMES on the FINAL reconstructed name (both paths)
    if combined in SKIP_NAMES:
        return None
    for w in PSEUDO_WORDS:
        if w in combined:
            return None

    return (first, last)

def is_personal(email):
    return email.split('@')[-1] in PERSONAL

def is_corp(email):
    return email.split('@')[-1] in CORP

def load_dedup():
    emails = set()
    with open('/tmp/cs_emails.txt') as f:
        for l in f:
            l = l.strip().lower()
            if '@' in l:
                emails.add(l)
    names = set()
    with open('/tmp/cs_names.txt') as f:
        for l in f:
            l = l.strip()
            if l:
                names.add(norm(l))
    name_fl = set()
    for n in names:
        parts = n.split()
        if len(parts) >= 2:
            name_fl.add(f"{parts[0]} {parts[-1]}")
    return emails, names, name_fl

def main():
    emails, names, name_fl = load_dedup()
    print(f"Loaded {len(emails)} dedup emails, {len(names)} dedup names")

    repos = [
        ('bnb-bsc', '/tmp/cs83_authors/bnb-chain_bsc_authors.txt'),
        ('0x-protocol', '/tmp/cs83_authors/0xProject_protocol_authors.txt'),
        ('safe-contracts', '/tmp/cs83_authors/safe-global_safe-contracts_authors.txt'),
        ('rippled', '/tmp/cs83_authors/ripple_rippled_authors.txt'),
        ('radix-scrypto', '/tmp/cs83_authors/radixdlt_radixdlt-scrypto_authors.txt'),
        ('hedera-services', '/tmp/cs83_authors/hashgraph_hedera-services_authors.txt'),
        ('aptos-core', '/tmp/cs83_authors/aptos_labs_aptos-core_full_authors.txt'),
        ('monero', '/tmp/cs83_authors/monero-project_monero_authors.txt'),
    ]

    g = defaultdict(list)
    for reponame, path in repos:
        if not os.path.exists(path):
            print(f"WARNING: {path} not found, skipping {reponame}")
            continue
        seen_email = set()
        with open(path, errors='ignore') as f:
            for line in f:
                raw_name, email = split_name_email(line)
                if not email or not raw_name:
                    continue
                if email in seen_email:
                    continue
                seen_email.add(email)
                if not is_personal(email):
                    continue
                if is_corp(email):
                    continue
                if 'noreply' in email or 'users.noreply' in email:
                    continue
                if email in emails:
                    continue
                parsed = parse_name(raw_name, email)
                if not parsed:
                    continue
                first, last = parsed
                nm = norm(f"{first} {last}")
                if nm in names:
                    continue
                fl = f"{first.lower()} {last.lower()}"
                if fl in name_fl:
                    continue
                g[reponame].append((first, last, email))

    total = 0
    for reponame, path in repos:
        if not os.path.exists(path):
            continue
        rows = g.get(reponame, [])
        total += len(rows)
        print(f"\n===== {reponame} ({len(rows)} fresh) =====")
        for first, last, email in rows:
            print(f"{first}\t{last}\t{email}")
    print(f"\nTOTAL FRESH: {total}")

if __name__ == '__main__':
    main()
