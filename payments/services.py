import hashlib
import hmac
import uuid
from decimal import Decimal
from django.conf import settings
from .models import PaymentTransaction


class PaymentService:
    """
    Domain service encapsulating payment creation, verification, and cross-module
    settlement updates (confirming card orders or unlocking unwatermarked HD videos).
    """

    @classmethod
    def create_order_payment(cls, user, order, gateway='demo', mark_paid=True):
        """Creates a PaymentTransaction for a physical card Order."""
        status = 'paid' if mark_paid else 'initiated'
        tx = PaymentTransaction.objects.create(
            user=user,
            order=order,
            purpose='card_order',
            amount=order.total,
            currency='INR',
            gateway=gateway,
            gateway_order_id=f"ord_{uuid.uuid4().hex[:12]}",
            gateway_payment_id=f"pay_{uuid.uuid4().hex[:12]}" if mark_paid else '',
            status=status,
        )
        return tx

    @classmethod
    def create_video_unlock_payment(cls, user, video_project, gateway='razorpay'):
        """Initiates a payment transaction to unlock unwatermarked HD video export."""
        amount = video_project.template.price if video_project.template else Decimal('399.00')
        is_free = (amount <= Decimal('0.00'))
        tx = PaymentTransaction.objects.create(
            user=user,
            video_project=video_project,
            purpose='video_hd_unlock',
            amount=amount,
            currency='INR',
            gateway=gateway,
            gateway_order_id=f"vid_{uuid.uuid4().hex[:12]}",
            gateway_payment_id=f"pay_free_{uuid.uuid4().hex[:10]}" if is_free else '',
            status='paid' if is_free else 'initiated',
        )
        if is_free:
            cls._unlock_video_project(video_project)
        return tx

    @classmethod
    def compute_signature(cls, gateway_order_id, gateway_payment_id):
        """Computes HMAC-SHA256 verification signature using configured gateway secret."""
        secret = (getattr(settings, 'RAZORPAY_KEY_SECRET', '') or '').strip()
        if not secret:
            if getattr(settings, 'DEBUG', False):
                secret = settings.SECRET_KEY
            else:
                return ''
        payload = f"{gateway_order_id}|{gateway_payment_id}".encode('utf-8')
        return hmac.new(secret.encode('utf-8'), payload, hashlib.sha256).hexdigest()

    @classmethod
    def verify_signature(cls, transaction, gateway_payment_id, provided_signature):
        """Verifies gateway payment signature with constant-time comparison."""
        if not gateway_payment_id or not provided_signature:
            return False
        expected = cls.compute_signature(transaction.gateway_order_id, gateway_payment_id)
        if not expected:
            return False
        return hmac.compare_digest(expected, str(provided_signature).strip())

    @classmethod
    def confirm_payment(cls, transaction, gateway_payment_id=''):
        """
        Marks a PaymentTransaction as paid and fulfills its linked Order or VideoProject.
        """
        transaction.status = 'paid'
        transaction.gateway_payment_id = gateway_payment_id or transaction.gateway_payment_id or f"pay_{uuid.uuid4().hex[:12]}"
        transaction.save(update_fields=['status', 'gateway_payment_id', 'updated_at'])

        if transaction.order and transaction.order.status == 'pending':
            transaction.order.status = 'confirmed'
            transaction.order.save(update_fields=['status', 'updated_at'])

        if transaction.video_project:
            cls._unlock_video_project(transaction.video_project)

        return transaction

    @staticmethod
    def _unlock_video_project(video_project):
        if video_project.is_watermarked:
            video_project.is_watermarked = False
            video_project.save(update_fields=['is_watermarked', 'updated_at'])
