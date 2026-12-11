"""
Sprint 9 healthcare review 2 (item 10): a banned finding already says where and since, so each banned substance's
reason now says only why (EN and BN). Lilial's Bangla text gains "can harm fertility"; zinc pyrithione gets a reason.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded

REASONS = (     # frozen on 11 Dec 2026 (Django review): later edits to safety.BANNED never change this migration
    ('mercury',
     'Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.',
     'পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।'),
    ('mercuric chloride',
     'Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.',
     'পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।'),
    ('mercurous chloride',
     'Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.',
     'পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।'),
    ('calomel',
     'Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.',
     'পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।'),
    ('ammoniated mercury',
     'Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.',
     'পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।'),
    ('hydrargyri',
     'Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.',
     'পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।'),
    ('mercuric iodide',
     'Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.',
     'পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।'),
    ('mercuric oxide',
     'Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.',
     'পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।'),
    ('hydrargyrum',
     'Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.',
     'পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।'),
    ('parod',
     'Mercury has no place in skincare: it damages the kidneys and nerves and is banned in cosmetics.',
     'পারদ ত্বকের যত্নের পণ্যে থাকার কথা নয়: এটি কিডনি ও স্নায়ুর ক্ষতি করে, প্রসাধনীতে নিষিদ্ধ।'),
    ('butylphenyl methylpropional',
     'Lilial, a fragrance: it can harm fertility.',
     'লিলিয়াল, একটি সুগন্ধি: এটি প্রজনন-ক্ষমতার ক্ষতি করতে পারে।'),
    ('zinc pyrithione',
     'An anti-dandruff ingredient: it can harm fertility.',
     'খুশকি-রোধী একটি উপাদান: এটি প্রজনন-ক্ষমতার ক্ষতি করতে পারে।'),
    ('hydroxyisohexyl 3-cyclohexene carboxaldehyde',
     'Lyral, a fragrance: a common cause of skin allergy.',
     'লাইরাল, একটি সুগন্ধি: ত্বকের অ্যালার্জির একটি সাধারণ কারণ।'),
    ('methyldibromo glutaronitrile',
     'A preservative: a strong cause of skin allergy.',
     'একটি প্রিজারভেটিভ: ত্বকে তীব্র অ্যালার্জি করে।'),
    ('dibutyl phthalate',
     'A phthalate: it can harm fertility.',
     'একটি থ্যালেট: এটি প্রজনন-ক্ষমতার ক্ষতি করতে পারে।'),
    ('diethylhexyl phthalate',
     'A phthalate: it can harm fertility.',
     'একটি থ্যালেট: এটি প্রজনন-ক্ষমতার ক্ষতি করতে পারে।'),
    ('hexachlorophene',
     'An antibacterial that can harm the nerves.',
     'একটি জীবাণুনাশক, যা স্নায়ুর ক্ষতি করতে পারে।'),
    ('4-methylbenzylidene camphor',
     'A UV filter that may disturb hormones.',
     'একটি ইউভি ফিল্টার, যা হরমোনে প্রভাব ফেলতে পারে।'),
    ('4-methylbenzylidene',
     '4-MBC, a UV filter that may disturb hormones.',
     '৪-এমবিসি, একটি ইউভি ফিল্টার, যা হরমোনে প্রভাব ফেলতে পারে।'),
    ('isopropylparaben',
     'A paraben without enough safety data.',
     'একটি প্যারাবেন, যার যথেষ্ট নিরাপত্তা-তথ্য নেই।'),
    ('isobutylparaben',
     'A paraben without enough safety data.',
     'একটি প্যারাবেন, যার যথেষ্ট নিরাপত্তা-তথ্য নেই।'),
    ('phenylparaben',
     'A paraben without enough safety data.',
     'একটি প্যারাবেন, যার যথেষ্ট নিরাপত্তা-তথ্য নেই।'),
    ('benzylparaben',
     'A paraben without enough safety data.',
     'একটি প্যারাবেন, যার যথেষ্ট নিরাপত্তা-তথ্য নেই।'),
    ('pentylparaben',
     'A paraben without enough safety data.',
     'একটি প্যারাবেন, যার যথেষ্ট নিরাপত্তা-তথ্য নেই।'),
    ('quaternium-15',
     'A preservative that releases formaldehyde.',
     'ফরমালডিহাইড ছাড়ে এমন একটি প্রিজারভেটিভ।'),
    ('lead acetate',
     'Lead compounds harm the nerves and kidneys.',
     'সীসার যৌগ স্নায়ু ও কিডনির ক্ষতি করে।'),
)


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return
    SafetySubstance = get_model("SafetySubstance")
    for term, reason, reason_bn in REASONS:
        SafetySubstance.objects.filter(level="banned", term=term).update(reason=reason, reason_bn=reason_bn)
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0033_ic6_search_and_suggestions"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
