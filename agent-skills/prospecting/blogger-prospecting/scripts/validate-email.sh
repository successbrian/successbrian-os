#!/bin/bash
# Blog-scout email quality validation
# Usage: bash validate-email.sh "email@example.com"
#    or: echo "email@example.com" | bash validate-email.sh
# Exit 0 = PASS, Exit 1 = FAIL

EMAIL="${1:-$(cat /dev/stdin 2>/dev/null)}"

[ -z "$EMAIL" ] && echo "FAIL: empty email" && exit 1

for prefix in contact@ admin@ info@ support@ noreply@ help@; do
  echo "$EMAIL" | grep -qi "^${prefix}" && echo "FAIL: role-prefixed ($prefix)" && exit 1
done

DOMAIN=$(echo "$EMAIL" | sed 's/.*@//')
echo "$DOMAIN" | grep -q '\.' || echo "FAIL: no TLD" && exit 1

for placeholder in example.com test.com testsite.com domain.com yourdomain.com; do
  [ "$DOMAIN" = "$placeholder" ] && echo "FAIL: placeholder domain" && exit 1
done

LOCAL=$(echo "$EMAIL" | sed 's/@.*//')
echo "$LOCAL" | grep -qE '^[0-9]+$' && echo "FAIL: numeric local part" && exit 1

echo "PASS"
exit 0