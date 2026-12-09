"""AI-0: the face_read task (FC-3), off, on the fake provider."""

from django.db import migrations


def create_task(apps, schema_editor):
    AITask = apps.get_model("ai", "AITask")
    AITask.objects.update_or_create(key="face_read", defaults={
        "description": "FC-3: optional AI read of one face photo (signals only; the engine's safety gates apply).",
        "provider": "fake",
        "enabled": False,
        "prompt_version": "fc3-2026-12",
        "schema_version": "fc3-2026-12",
        "allows_photos": True,
        "allows_personal_data": False,
        "daily_limit_per_user": 5,
        "monthly_budget_usd": 0,
        "max_tokens": 400,
    })


def remove_task(apps, schema_editor):
    apps.get_model("ai", "AITask").objects.filter(key="face_read").delete()


class Migration(migrations.Migration):
    dependencies = [("ai", "0001_initial")]
    operations = [migrations.RunPython(create_task, remove_task)]
