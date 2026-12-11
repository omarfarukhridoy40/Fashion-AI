"""
HD-8 (Sprint 7) bug bash, Sprint 5 DR-4 (security pass L2): a doctor whose verification the owner removed could still write
notes and set call links on their confirmed bookings. They already lost sight of the patient's details (security review H2);
now writing stops too.
"""

from django.test import override_settings

from doctor import services
from doctor.models import ConsultationNote, Doctor
from doctor.tests.test_dr2 import STORAGES
from doctor.tests.test_dr4 import ConsultationTest


@override_settings(BKASH_NUMBER="01700000000", STORAGES=STORAGES, ADMINS=[("Owner", "owner@example.test")])
class UnverifiedDoctorTest(ConsultationTest):
    def unverify(self):
        Doctor.objects.filter(pk=self.doctor.pk).update(verified=False)
        self.booking.refresh_from_db()

    def test_no_notes_after_verification_is_removed(self):
        self.confirm()
        self.start_now()
        self.unverify()
        self.assertEqual(services.save_consultation(self.booking, "Note", "Advice"), ["not_allowed"])
        self.assertFalse(ConsultationNote.objects.exists())
        self.assertFalse(services.booking_card(self.booking, for_doctor=True)["can_write_notes"])

    def test_no_call_link_after_verification_is_removed(self):
        self.confirm()
        self.unverify()
        self.assertEqual(services.set_video_link(self.booking, "https://meet.google.com/abc-defg-hij"), ["not_allowed"])
