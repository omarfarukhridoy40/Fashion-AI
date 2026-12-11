from django.apps import AppConfig


class DoctorConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "doctor"
    verbose_name = "Doctor booking"

    def ready(self):
        # The receivers are local functions: weak=False keeps them connected (a weak reference was collected outside development).
        from django.db.models.signals import post_delete

        from . import checks  # noqa: F401  (registers the deploy check)
        from .models import BookingPhoto

        import logging

        from django.db import transaction

        logger = logging.getLogger("doctor")

        def remove_file(sender, instance, **kwargs):
            # DR-2: deleting a photo row (directly, by CASCADE or delete-my-data) removes the file too.
            # Review M1: only after the delete commits, and a storage error is logged, never raised.
            if not instance.image:
                return
            storage, name = instance.image.storage, instance.image.name

            def delete_file():
                try:
                    storage.delete(name)
                except Exception:
                    logger.exception("doctor: could not delete a booking photo file")

            transaction.on_commit(delete_file)

        post_delete.connect(remove_file, sender=BookingPhoto, dispatch_uid="dr2-photo-file", weak=False)

        from django.db.models.signals import pre_delete

        from . import rules
        from .models import Booking, UsedTxid

        from django.utils import timezone

        def _day(moment):
            return timezone.localdate(moment) if moment else None     # S8-7: the date only

        def keep_payment_record(sender, instance, **kwargs):
            # Security review H1: however a booking is deleted (delete-my-data, account CASCADE), its TxID stays used.
            if instance.bkash_txid:
                UsedTxid.objects.get_or_create(txid_hash=rules.txid_hash(instance.bkash_txid), defaults={
                    "fee_bdt": instance.fee_bdt, "status": instance.status, "submitted_at": _day(instance.payment_submitted_at),
                    "confirmed_at": _day(instance.payment_confirmed_at)})

        pre_delete.connect(keep_payment_record, sender=Booking, dispatch_uid="s5-security-txid-ledger", weak=False)
