# Web Discovery Techniques for Yoga Studios and Wellness Centers

## Extracting Instructor Names from WordPress Visual Composer data-bg Attributes
Many WordPress sites using Visual Composer (WPBakery Page Builder) store instructor information in `data-bg` attributes. See references/wordpress-visual-composer-data-bg-extraction.md for detailed technique.

## Meetup.com Event Organizer and Attendee Extraction
As documented in fresno-cron-execution skill:
- Search result pages contain `__NEXT_DATA__` JSON script tag with group organizer/member names
- Extract by fetching `/find/?location=us--ca--fresno&source=EVENTS&keywords={wellness|fitness|networking|entrepreneur}`
- Recursively walk the JSON for "First Last" pattern strings
- Yields ~11 real person names per 6-keyword cycle (11 real names from 30 candidates after noise filtering)

## Implementation Notes
- These techniques are particularly valuable when NPI API is saturated
- Always verify extracted names against existing database to avoid duplicates
- Combine with other verification methods to ensure lead quality
- Some sites may require full browser headers to avoid HTTP 403/406 errors