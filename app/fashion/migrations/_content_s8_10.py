"""
Frozen content snapshot: S8-10 (owner decision 12), 11 December 2026. Used by migration 0013 and load_fashion_data.

RS-4e open question 1 closed: the Apex search template https://apex4u.com/search/{q} was re-checked in a browser on
11 Dec 2026 and lists matching shoes with prices once the page's script runs (the earlier "no results" was the page
before its script ran). Do NOT edit it to change content: content changes get their own data migration.
"""

import datetime

APEX_CHECKED_ON = datetime.date(2026, 12, 11)
SHOP_UPDATES = {"apex": {"verified": True, "last_checked": APEX_CHECKED_ON}}
