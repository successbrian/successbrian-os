#!/bin/sh
# B57 blog-search cadence chain (6-hourly alpha cron, flock-guarded
# there). A script because the inline crontab chain outgrew the
# crontab line-length limit at piece 10. Order matters: sync ->
# crawl -> promote -> intake -> store export/reconcile -> face
# export/check -> blocks export/check. Any failure stops the chain
# (set -e) so drift is loud in the log, never papered over.
set -e
/usr/bin/python3 /home/successbrian/successbrian-os/tools/blog-search/blog_search.py --sync
/usr/bin/python3 /home/successbrian/successbrian-os/tools/blog-search/blog_search.py --crawl-discover
/usr/bin/python3 /home/successbrian/successbrian-os/tools/blog-search/blog_search.py --promote-discovered
/usr/bin/python3 /home/successbrian/successbrian-os/tools/blog-search/blog_search.py --intake-zero-results
/usr/bin/python3 /home/successbrian/successbrian-os/tools/blog-search/blog_search.py --export-dashnex-store
/usr/bin/python3 /home/successbrian/successbrian-os/tools/blog-search/blog_search.py --dashnex-reconcile
/usr/bin/python3 /home/successbrian/successbrian-os/tools/blog-search/blog_search.py --export-search-face
/usr/bin/python3 /home/successbrian/successbrian-os/tools/blog-search/blog_search.py --search-face-check
/usr/bin/python3 /home/successbrian/successbrian-os/tools/blog-search/blog_search.py --export-search-blocks
/usr/bin/python3 /home/successbrian/successbrian-os/tools/blog-search/blog_search.py --search-blocks-check
