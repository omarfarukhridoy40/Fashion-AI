"""
OD-3 follow-up (Sprint 12, 13 Dec 2026, the healthcare-reviewer question). Matches the seed load_initial_data uses
(skin/ingredient_data/safety.py _BSTI_2022, _BSTI_2022_HYDROQUINONE and BSTI_2022_HYDROQUINONE).

The 13 July 2022 BSTI notice, as TBS News reported it, gives a mercury figure for all 17 products and a hydroquinone figure
(over the 5 ppm limit) for two only: Aneeza Gold Whitening Cream (30.25 ppm) and Gold Whitening Cream (8.20 ppm). The reason
said "mercury and hydroquinone" on all 17. The other fifteen now name mercury only; the two keep the old text, which is right
for them.

Rows are found by the notice date and their stored name key. Only a reason (English or Bangla) that still holds the old seed
text is changed, so an admin's edit is kept. Frozen here: later edits to the seed never change this migration. Reversible.
Skips an empty database.
"""

import datetime

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded

DAY = datetime.date(2022, 7, 13)
OLD = ("Named by BSTI on 13 July 2022 for mercury and hydroquinone above the legal limits.",
       "বিএসটিআই ১৩ জুলাই ২০২২ তারিখে পারদ ও হাইড্রোকুইনোন সীমার বেশি পাওয়ায় এর নাম প্রকাশ করেছে।")
MERCURY_ONLY = ("Named by BSTI on 13 July 2022 for mercury above the legal limit.",
                "বিএসটিআই ১৩ জুলাই ২০২২ তারিখে আইনি সীমার বেশি পারদ পাওয়ায় এর নাম প্রকাশ করেছে।")
# The fifteen products of that notice named for mercury only (BannedProduct.norm).
MERCURY_ONLY_NORMS = (
    "goree whitening cream", "chandni whitening cream", "new face whitening cream", "due cream", "golden pearl cream",
    "faiza cream", "noor herbal beauty cream", "noor herbal gold cream", "white pearl plus whitening cream",
    "pax whitening cream", "fresh and white whitening cream", "face lift whitening cream", "face fresh whitening cream",
    "chinese dr rashel night cream", "4k plus whitening cream",
)


def _apply(apps, forward):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    old, new = (OLD, MERCURY_ONLY) if forward else (MERCURY_ONLY, OLD)
    rows = get_model("BannedProduct").objects.filter(regulator="BSTI", source_date=DAY, norm__in=MERCURY_ONLY_NORMS)
    rows.filter(reason=old[0]).update(reason=new[0])
    rows.filter(reason_bn=old[1]).update(reason_bn=new[1])
    clear_content_cache()


def forwards(apps, schema_editor):
    _apply(apps, True)


def backwards(apps, schema_editor):
    _apply(apps, False)


class Migration(migrations.Migration):

    dependencies = [
        ('skin', '0052_od3_banned_product_substance'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
