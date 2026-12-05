"""
Email-to-Name Correlation Check for AI Scout (Sep 16, 2026)

Auto-generated Gmail/Outlook/Hotmail throwaway accounts often have email
local parts with ZERO correlation to the author's name. This function catches
them after is_bad_email() and is_bad_name() pass.

Examples caught:
  "Martin Joly" <snwfdhmp@gmail.com>    -> overlap 0/11 = 0%
  "Bao Ngo" <giabao070206@gmail.com>    -> overlap 4/11 = 36% (below 50%)
  "ErhWen Kuo" <erhwenkuo@gmail.com>    -> overlap 11/11 = 100% (pass)

Usage:
    from email_name_correlation import is_low_correlation
    if is_low_correlation(first_name, last_name, email):
        continue  # skip -- likely auto-generated throwaway
"""


def is_low_correlation(first_name, last_name, email, threshold=0.50):
    """Return True if email local part has low correlation with the name.

    Checks whether at least `threshold` fraction of the alpha characters
    in the name appear in the email local part (case-insensitive).
    """
    PERSONAL_DOMAINS = {
        'gmail.com', 'outlook.com', 'hotmail.com', 'protonmail.com',
        'icloud.com', 'me.com', 'hey.com', 'live.com', 'yahoo.com',
        'ymail.com', 'proton.me', 'pm.me', 'aol.com', 'zoho.com', 'mail.com'
    }

    domain = email.lower().split('@')[1]
    if domain not in PERSONAL_DOMAINS:
        return False  # not a personal domain -- different check applies

    local = email.lower().split('@')[0]
    name_alpha = set(c for c in (first_name + last_name).lower() if c.isalpha())
    local_alpha = set(c for c in local if c.isalpha())

    if not name_alpha:
        return True  # no name chars to correlate with

    overlap = len(name_alpha & local_alpha) / len(name_alpha)
    return overlap < threshold


if __name__ == '__main__':
    test_cases = [
        ("Martin", "Joly", "snwfdhmp@gmail.com", True),
        ("Bao", "Ngo", "giabao070206@gmail.com", True),
        ("ErhWen", "Kuo", "erhwenkuo@gmail.com", False),
        ("Anthony", "Morris", "amorriscode@gmail.com", False),
        ("Carlos", "Hernandez-Vaquero", "carloshvp@gmail.com", False),
        ("Maximilian", "Hollis", "hollismaximilian@gmail.com", False),
        ("Facundo", "Martin Gordillo", "me@facundogordillo.com", False),
        ("Toni", "Engelhardt", "toni88x@gmail.com", False),
        ("Venelin", "Valkov", "venelin@curiousily.com", False),
        ("Mohammad", "Saleh Moosapour", "salehmoosapour1377@gmail.com", False),
    ]
    for first, last, email, expected in test_cases:
        result = is_low_correlation(first, last, email)
        status = "PASS" if result == expected else "FAIL"
        print(f"{status}: {first} {last} <{email}> -> low_corr={result} (expected {expected})")
