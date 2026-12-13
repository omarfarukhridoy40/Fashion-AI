"""
HD-6 (Sprint 7): demo data for showing the app on a staging site (docs/DEMO_SCRIPT.md).

    python manage.py seed_demo                    # DEBUG on (development)
    python manage.py seed_demo --force-staging    # a staging site (DEBUG off)
    python manage.py seed_demo --clear            # remove everything it made

Never in production (DJANGO_ENVIRONMENT=production), even with --force-staging. Everything it makes is marked:
users on @demo.example.com, a doctor called "Dr. Demo", trend items and products named "[DEMO] ...", products with
is_demo set. Running it again refreshes the same rows and prints new passwords (it never prints them otherwise).
"""

import secrets
from datetime import datetime, time, timedelta
from types import SimpleNamespace

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.test import override_settings
from django.utils import timezone

from skin.views import CONSENT_VERSION

DOMAIN = "@demo.example.com"
DEMO_PREFIX = "[DEMO] "
BMDC = "A-000000000"     # not a real registration number: marks the demo doctor

USERS = {   # key: (username, first, last, phone, staff)
    "patient": ("demo_patient", "Nadia", "Demo", "01900000001", False),
    "fresh": ("demo_newuser", "Rafi", "Demo", "01900000002", False),
    "doctor": ("demo_doctor", "Demo", "Doctor", "01900000003", False),
    "owner": ("demo_owner", "Owner", "Demo", "01900000004", True),
}

# A plausible oily, acne-prone 20-something (no red flags, not pregnant), saved with consent.
ANSWERS = {"after_wash": "normal", "after_hours": "oily_tzone", "pores": "visible", "flaky": "no", "concerns": ["acne", "pigmentation"],
           "reaction": "fine", "age_group": "adult_20_27", "experience": "basic", "mark_tendency": "lingers",
           "sun_exposure": "medium_sun", "pregnancy": "no", "consent": "yes", "save": True,
           "consent_version": CONSENT_VERSION}       # SEC-1 LOW-1 (F1): the save checks the version of the consent text

TRENDS = [   # title, title_bn, why, why_bn, ingredient key, concerns
    ("Niacinamide serums", "নিয়াসিনামাইড সিরাম", "Everyone is talking about it for oily skin and marks.",
     "তৈলাক্ত ত্বক আর দাগের জন্য সবাই এটা নিয়ে কথা বলছে।", "niacinamide", ["acne", "pigmentation"]),
    ("Gel moisturisers for humid days", "আর্দ্র দিনের জন্য জেল ময়েশ্চারাইজার", "Light textures for Dhaka's heat.",
     "ঢাকার গরমে হালকা টেক্সচার।", "hyaluronic_acid", []),
    ("Sunscreen you reapply", "আবার লাগানো যায় এমন সানস্ক্রিন", "Sticks and sprays for midday top-ups.",
     "দুপুরে আবার লাগানোর জন্য স্টিক আর স্প্রে।", "spf", []),
]


class Command(BaseCommand):
    help = "Demo users, a verified demo doctor with slots, a paid demo booking, demo trends and demo products (staging only)."

    def add_arguments(self, parser):
        parser.add_argument("--force-staging", action="store_true", help="Run with DEBUG off (a staging site). Never in production.")
        parser.add_argument("--clear", action="store_true", help="Remove everything seed_demo made, and nothing else.")

    def handle(self, *args, **options):
        if getattr(settings, "ENVIRONMENT", "") == "production":
            raise CommandError("seed_demo never runs in production (DJANGO_ENVIRONMENT=production).")
        from core.demo import demo_allowed

        if not demo_allowed() and not options["clear"]:          # S8-4: --clear still works, to remove demo data
            raise CommandError("Demo data is off. Set DJANGO_ALLOW_DEMO=1 on a staging or development site (owner decision, S8-4).")
        if not settings.DEBUG and not options["force_staging"]:
            raise CommandError("DEBUG is off. On a staging site, run it again with --force-staging.")
        if options["clear"]:
            self.clear()
            return
        # Booking emails would go to @demo.example.com and the owner: keep them in memory instead.
        with override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
            with transaction.atomic():
                call_command("seed_demo_products", stdout=self.stdout)
                passwords = self.users()
                self.result()
                doctor = self.doctor()
                self.trends()
                self.booking(doctor)
        self.stdout.write(self.style.SUCCESS("Demo ready. Sign in with (shown once; run again for new passwords):"))
        for key, password in passwords.items():
            self.stdout.write(f"  {key:8} {key}{DOMAIN}  {password}")

    # ── parts ──────────────────────────────────────────────────────────────
    def user(self, key):
        return get_user_model().objects.get(email=f"{key}{DOMAIN}")

    def users(self):
        passwords = {}
        for key, (username, first, last, phone, staff) in USERS.items():
            user = get_user_model().objects.filter(email=f"{key}{DOMAIN}").first()
            if user is None:
                user = get_user_model().objects.create_user(username=username, email=f"{key}{DOMAIN}", password=None,
                                                            phone_number=phone, first_name=first, last_name=last)
            passwords[key] = secrets.token_urlsafe(12)
            user.set_password(passwords[key])
            user.is_staff = user.is_superuser = staff
            user.save()
        return passwords

    def result(self):
        from api.serializers import AnalyzeRequestSerializer
        from api.views import _quiz_querydict
        from skin.models import UserSkinProfile
        from skin.views import _persist_skin_profile, _run_full_analysis

        patient = self.user("patient")
        if UserSkinProfile.objects.filter(linked_user=patient).exists():
            return
        serializer = AnalyzeRequestSerializer(data=ANSWERS)
        serializer.is_valid(raise_exception=True)
        post = _quiz_querydict(serializer.validated_data)
        result = _run_full_analysis(post, user=patient)
        if result.get("error"):
            raise CommandError(f"The demo answers no longer analyse: {result.get('message')}")
        _persist_skin_profile(SimpleNamespace(user=patient, POST=post), result, post=post)

    def doctor(self):
        from doctor import rules, services
        from doctor.models import Doctor

        doctor, _ = Doctor.objects.update_or_create(user=self.user("doctor"), defaults={
            "display_name": "Dr. Demo (demo account)", "display_name_bn": "ডা. ডেমো (ডেমো অ্যাকাউন্ট)", "bmdc_number": BMDC,
            "verified": True, "fee_bdt": 500, "speaks_bangla": True, "speaks_english": True,
            "bio": "A demo doctor for showing the app. Not a real person; bookings with this doctor are not real consultations.",
            "bio_bn": "অ্যাপ দেখানোর জন্য একজন ডেমো ডাক্তার। আসল মানুষ নন; এই ডাক্তারের সাথে বুকিং আসল পরামর্শ নয়।"})
        if doctor.verified_at is None:
            Doctor.objects.filter(pk=doctor.pk).update(verified_at=timezone.now())
        # Evenings for the next 7 days, 7 pm and 8 pm Dhaka time (rules.slot_errors refuses overlaps and the past).
        today = timezone.now().astimezone(rules.DHAKA).date()
        for day in range(1, 8):
            for hour in (19, 20):
                start = datetime.combine(today + timedelta(days=day), time(hour), tzinfo=rules.DHAKA)
                services.add_slot(doctor, start, 30)
        return doctor

    def trends(self):
        from skin.models import Product, TrendItem

        for title, title_bn, why, why_bn, key, concerns in TRENDS:
            product = Product.objects.filter(is_demo=True, ingredient_key=key).order_by("budget_tier").first()
            TrendItem.objects.update_or_create(title=DEMO_PREFIX + title, defaults={
                "title_bn": DEMO_PREFIX + title_bn, "why_trending": why, "why_trending_bn": why_bn, "ingredient_keys": [key],
                "fit_concerns": concerns, "product": product, "active": True, "week_of": timezone.localdate()})

    def booking(self, doctor):
        from doctor import services
        from doctor.models import Booking

        patient = self.user("patient")
        if Booking.objects.filter(patient=patient, doctor=doctor).exists():
            return
        slot = doctor.slots.filter(starts_at__gt=timezone.now() + timedelta(days=1)).order_by("starts_at").first()
        booking, errors = services.create_booking(patient, doctor, slot.pk, reason="Demo: acne on my cheeks and marks that stay.",
                                                  share_result=True, consent=True)
        if errors:
            raise CommandError(f"The demo booking failed: {errors}")
        errors = services.submit_payment(booking, "DEMO000001")     # paid, waiting for the owner to confirm it in admin
        if errors:
            raise CommandError(f"The demo payment failed: {errors}")

    def clear(self):
        from doctor.models import Booking, Doctor
        from skin.models import Product, TrendItem

        with transaction.atomic():
            demo_users = get_user_model().objects.filter(email__endswith=DOMAIN)
            Booking.objects.filter(patient__in=demo_users).delete()
            Booking.objects.filter(doctor__bmdc_number=BMDC).delete()
            Doctor.objects.filter(bmdc_number=BMDC).delete()
            trends = TrendItem.objects.filter(title__startswith=DEMO_PREFIX).delete()[0]
            users = demo_users.delete()[0]
            products = Product.objects.filter(is_demo=True, name__startswith=DEMO_PREFIX).delete()[0]
        self.stdout.write(self.style.SUCCESS(f"Removed the demo: {users} user rows, {trends} trend items, {products} product rows."))
