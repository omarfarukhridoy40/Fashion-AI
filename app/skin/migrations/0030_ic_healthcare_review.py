"""
Sprint 9 healthcare review of IC-1 … IC-4: "bha" is no longer an exact name for salicylic acid (labels also use it for
butylated hydroxyanisole); capryloyl salicylic acid and betaine salicylate join the pregnancy floor; willow bark asks a
doctor in pregnancy; 4-MBC and Quaternium-15 move to the banned list (EU Annex II). Reloads fill the rest.
"""

from django.db import migrations

from skin.content_sync import clear_content_cache, content_is_seeded
from skin.ingredient_data import load_knowledge
from skin.ingredient_data.safety import load_safety

MBC_TEXT = ("A UV filter that is no longer allowed in cosmetics sold in the EU (since 2025).",
            "একটি ইউভি ফিল্টার, যা ২০২৫ সাল থেকে ইউরোপীয় ইউনিয়নে প্রসাধনীতে আর অনুমোদিত নয়।")


def forwards(apps, schema_editor):
    def get_model(name):
        return apps.get_model("skin", name)

    if not content_is_seeded(get_model):
        return      # a fresh install gets all of this from load_initial_data
    Ingredient, IngredientAlias, IngredientFlag = get_model("Ingredient"), get_model("IngredientAlias"), get_model("IngredientFlag")
    IngredientAlias.objects.filter(norm="bha", ingredient__key="salicylic_acid").delete()
    IngredientFlag.objects.filter(flag="pregnancy_ask_doctor",
                                  ingredient__key__in=["capryloyl_salicylic_acid", "betaine_salicylate"]).delete()
    IngredientFlag.objects.filter(flag="uv_filter", ingredient__key="methylbenzylidene_camphor_4").delete()
    Ingredient.objects.filter(key="methylbenzylidene_camphor_4").update(
        what_it_does=MBC_TEXT[0], what_it_does_bn=MBC_TEXT[1], family_key="")
    load_knowledge(Ingredient, IngredientAlias, IngredientFlag)
    load_safety(get_model("SafetySubstance"), get_model("BannedProduct"), Ingredient)
    clear_content_cache()


class Migration(migrations.Migration):

    dependencies = [
        ("skin", "0029_ic5_product_checker"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
