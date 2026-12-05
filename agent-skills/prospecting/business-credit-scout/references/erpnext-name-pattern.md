# ERPNext Name-From-Email Pattern

When extracting emails from ERPNext/Frappe GitHub repo commits, commit author names are often GitHub usernames (single tokens like `pandiyan`, `nareshkannasln`, `khushi8112`) that cannot be used as person names. However, the email local-part encodes the real name:

| Commit Author | Email | Real Name |
|--------------|-------|-----------|
| pandiyan | pandiyanpalani37@gmail.com | Pandiyan Palani |
| nareshkannasln | nareshkannashanmugam@gmail.com | Naresh Kannan |
| khushi8112 | khushirawat23@navgurukul.org | Khushi Rawat |
| Jatin3128 | jatinsarna8@gmail.com | Jatin Sarna |

**Extraction method**: Split email local-part on `.`, `_`, `-` and map segments to name components. For Indian names, look for common first-name prefixes (pandiyan, naresh, khushi, jatin) and surname suffixes.

**Applicability**: This pattern is common among Indian developers contributing to ERPNext/Frappe ecosystem repos. Check frappe/erpnext, frappe/frappe, and related repos for this pattern.

**Quality**: All 4 candidates from this pattern were net-new, real names, valid personal email domains. Score: 3-4 (Gmail personal domain +2, HN/source bonus varies).
