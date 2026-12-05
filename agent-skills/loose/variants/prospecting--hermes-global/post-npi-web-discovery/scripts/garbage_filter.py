#!/usr/bin/env python3
"""
Garbage Word Filter for Post-NPI Web Discovery
Reusable name validation module for filtering business/role names from real person names.
"""

import re

# Base garbage words from lead-finding-free-sources skill
BASE_GARBAGE_WORDS = {
    # Roles & titles
    'Staff','Team','About','Contact','Owner','Manager','Director','Founder',
    'Principal','Instructor','Coach','Therapist','Doctor','Professor',
    'Headshot','Photo','Gallery','Services','Schedule','Classes','Location',
    'Privacy','Policy','Terms','Conditions','Copyright','Submit','Apply',
    'Information','Story','Mission','Values','Meet','Join','Learn','View','All',
    'More','Back','Next','Previous','Page','Home','Menu','Close','Open',
    'Search','Subscribe','Login','Register','Sign','Help','Support','FAQ',
    'Blog','Events','News','Press','Media','Social','Share','Facebook',
    'Twitter','Instagram','Email','Print','Send','Order','Donation','Memory',
    'Guest','Book','Website','Grief','Support','Serving','Daily','Horoscope',
    'Newsletter','Archives','Funeral','Chapel','Annual','Starter','Kit','Brand',
    'MLM','Creek','Walk','Time','Your','Referral','Special','Offer','Free',
    'Consultation','Wellness','Balanced','Connected','Transformation','Spa',
    'Massage','Love','Healing','Places','Nails','Inc','LLC','Corp','PC',
    'Studio','Center','Club','Gym','Health','Fitness','Training','Visit','Hire',
    'Top','Car','Life','Business','Group','Digital','Marketing','Insurance',
    'Solutions','Network','Independent','Consultant','Sales','Products',
    'Distribution','Supplier','Distributor','Avon','Pampered','Scentsy',
    'Tupperware','Mary','Kay','Arbonne','Herbalife','doTERRA','Norwex','Monat',
    'Beachbody','Melaleuca','USANA','Plexus','It','Works','Advocare','Quixtar',
    'Optavia','Le-Vel','Ruby','Rouge','Lipsense','Senegence','Pure','Romance',
    'Cosmetics','Nutrilite','Care','Home','Vitamin','Supplement','Weight',
    'Loss','Clean','Choice','Essential','Oils','Aromatherapy','Jewelry',
    'Fashion','Gift','Set','Clinic','Institute','Academy','Association',
    'Co','Cos','LCSW','LMFT','LPC','PhD','PsyD','RN','MD','DC','ND','MS',
    'RDN','CDE','BS','BA','MSN','APRN','FNP','LVN','LPN','CPT','CSCS',
    'AAS','CFRN','CNML','PCC','NC','ACE','AFAA','NASM','ISSA','Yoga',
    'Teacher','Trained','Licensed','Registered','Professional','Clinical',
    'Specialist','Technologist','Assistant','Aide','Associate','Manager',
    'Director','Coordinator','Administrator','Executive','President','CEO',
    'Board','Member','Volunteer','Patient','Client','Customer','Student',
    'Graduate','Engineer','Architect','Designer','Developer','Builder',
    'Contractor','Officer','Council','Committee','Division','Unit','Branch',
    'Office','Room','Building','Campus','Plaza','Mall','Store','Shop',
    'Restaurant','Cafe','Bar','Hotel','Spa','Salon','Barber','Beauty',
    'Retail','Wholesale','Manufacturing','Construction','Services',
    'Systems','Technology','Software','Hardware','Data','Cloud','Security',
    'Maintenance','Repair','Installation','Consulting','Legal','Accounting',
    'Financial','Investment','Property','Development','Advertising','Public',
    'Relations','Communications','Media','Content','Creative','Production',
    'Photography','Videography','Music','Art','Entertainment','Gaming',
    'Sports','Recreation','Outdoor','Indoor','Medical','Dental','Vision',
    'Hearing','Treatment','Rehabilitation','Recovery','Prevention','Screening',
    'Diagnostic','Emergency','Urgent','Pediatric','Geriatric','Psychiatric',
    'Psychological','Social','Community','Private','Non-Profit','For-Profit',
    'Marriage','Family','School','Geriatric','Home','Health','Aide','Nurse',
    'Midwife','Pharmacist','Optometrist','Psychologist','Social','Worker',
    'Counselor','Therapist','Coach','Consultant','Specialist','Technologist',
    'Assistant','Practitioner','Provider','Professional','Associate','Resident',
    'Fellow','Intern','Attending','Surgeon','Physician','Nurse','Practitioner',
    'Registered','Licensed','Certified','Accredited','Board','Eligible',
    # Location words
    'California','Fresno','Clovis','Madera','Visalia','Tulare','Hanford',
    'Central','Valley','San','Joaquin','County','City','State','University',
    'College','Hospital','Medical','Center','Clinic','Practice','Group',
    'Associates','Partners','Professional','Services','Health','Wellness',
    'Fitness','Nutrition','Dietary','Acupuncture','Massage','Chiropractic',
    'Optometry','Audiology','Pharmacy','Laboratory','Radiology','Pathology',
}

# Fresno-specific additions (fitness/wellness false positives)
FRESNO_GARBAGE = {
    'Coach','Trainer','Fitness','Wellness','Health','Gym','Studio','Center',
    'Club','Yoga','Instructor','Teacher','Personal','Certified','Licensed',
    'Registered','Professional','Clinical','Specialist','Director','Manager',
    'Owner','Founder','CEO','President','Sears','Call','Us'
}

# Combined set for Fresno metro
GARBAGE_WORDS = BASE_GARBAGE_WORDS | FRESNO_GARBAGE

# Pre-compute lowercase for case-insensitive matching
GARBAGE_LOWER = {w.lower() for w in GARBAGE_WORDS}


def is_real_person_name(first: str, last: str) -> bool:
    """
    Validate that first+last name looks like a real person name, not a business/role.
    
    Args:
        first: First name (already stripped)
        last: Last name (already stripped)
    
    Returns:
        True if likely a real person name
    """
    if not first or not last:
        return False
    
    first = first.strip()
    last = last.strip()
    
    # Title case check
    if not first[0].isupper() or not last[0].isupper():
        return False
    
    # Length bounds
    if len(first) < 2 or len(first) > 20:
        return False
    if len(last) < 2 or len(last) > 35:
        return False
    
    # Alpha + hyphen/apostrophe only
    if not re.match(r'^[A-Za-z]+(?:[-\'][A-Za-z]+)*$', first):
        return False
    if not re.match(r'^[A-Za-z]+(?:[-\'][A-Za-z]+)*$', last):
        return False
    
    # Garbage word check (case-insensitive)
    if first.lower() in GARBAGE_LOWER or last.lower() in GARBAGE_LOWER:
        return False
    
    # Single-word titles that slip through
    TITLE_WORDS = {'Dr', 'Mr', 'Mrs', 'Ms', 'Prof', 'Rev', 'Pastor', 'Reverend',
                   'Coach', 'Trainer', 'Doctor', 'Professor', 'Master', 'Chief',
                   'Head', 'Lead', 'Senior', 'Junior', 'Primary', 'Senior'}
    if first in TITLE_WORDS:
        return False
    
    # Common English words that match pattern but aren't names
    COMMON_WORDS = {'The', 'A', 'And', 'Or', 'Of', 'In', 'On', 'At', 'To', 'For',
                    'With', 'By', 'From', 'As', 'Is', 'Are', 'Was', 'Were', 'Be',
                    'Been', 'Being', 'Have', 'Has', 'Had', 'Do', 'Does', 'Did',
                    'Will', 'Would', 'Could', 'Should', 'May', 'Might', 'Can',
                    'Need', 'Dare', 'Ought', 'Used', 'Let', 'Us', 'Our', 'We',
                    'You', 'Your', 'They', 'Them', 'Their', 'His', 'Her', 'She',
                    'Him', 'Me', 'My', 'Let', 'Our'}
    if first in COMMON_WORDS or last in COMMON_WORDS:
        return False
    
    return True


def filter_leads(leads: list) -> list:
    """
    Filter a list of lead dicts, keeping only those with real person names.
    
    Args:
        leads: List of dicts with 'first' and 'last' keys
    
    Returns:
        Filtered list
    """
    return [l for l in leads if is_real_person_name(l.get('first', ''), l.get('last', ''))]


def dedup_leads(leads: list) -> list:
    """
    Deduplicate leads by (first, last, city, email).
    
    Args:
        leads: List of lead dicts
    
    Returns:
        Deduplicated list
    """
    seen = set()
    unique = []
    for l in leads:
        key = (l.get('first', '').lower(), l.get('last', '').lower(),
               l.get('city', '').lower(), l.get('email', '').lower())
        if key not in seen:
            seen.add(key)
            unique.append(l)
    return unique


if __name__ == '__main__':
    # Quick self-test
    test_cases = [
        ('John', 'Smith', True),
        ('Coach', 'Smith', False),  # garbage first
        ('John', 'Trainer', False),  # garbage last
        ('Dr', 'Smith', False),      # title
        ('Sears', 'Wellness', False), # garbage both
        ('Call', 'Us', False),       # garbage phrase
        ('Jane', 'Doe', True),
        ('Mary-Jane', "O'Connor", True),
        ('A', 'Smith', False),       # too short
        ('John', 'S', False),        # too short
    ]
    
    print("Self-test:")
    for first, last, expected in test_cases:
        result = is_real_person_name(first, last)
        status = '✅' if result == expected else '❌'
        print(f"  {status} {first} {last} -> {result} (expected {expected})")